"""Deterministic INT8 GBDT quantizer & C++ header exporter for ESP32-S3/ESP32 firmware."""
import json
import os
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from train_calibrate_eval import DATA_CSV, FEATURES, engineer_features

OUT_HEADER = os.path.join("firmware", "include", "gbdt_model_int8.h")


def export_model():
    os.makedirs(os.path.dirname(OUT_HEADER), exist_ok=True)
    df = engineer_features(pd.read_csv(DATA_CSV))
    tr = df["unit_id"].isin(["RT01", "RT02"]).values
    te = (df["unit_id"] == "RT03").values

    X_tr, y_tr = df.loc[tr, FEATURES].values, df.loc[tr, "ref_pm25"].values
    X_te, y_te = df.loc[te, FEATURES].values, df.loc[te, "ref_pm25"].values

    model = xgb.XGBRegressor(
        n_estimators=50,
        max_depth=4,
        learning_rate=0.06,
        subsample=0.85,
        colsample_bytree=0.9,
        monotone_constraints=(1, 0, 0, 0, 0, 0, 0),
        base_score=float(np.mean(y_tr)),
        random_state=42,
        n_jobs=1,
    )
    model.fit(X_tr, y_tr)
    y_float = model.predict(X_te)

    booster = model.get_booster()
    trees = booster.get_dump(dump_format="json")
    base_score = float(np.mean(y_tr))

    # Extract all leaf weights to determine global int8 quantization scale
    all_leaves = []
    parsed_trees = [json.loads(t) for t in trees]

    def collect_leaves(node):
        if "leaf" in node:
            all_leaves.append(float(node["leaf"]))
        else:
            for ch in node.get("children", []):
                collect_leaves(ch)

    for t in parsed_trees:
        collect_leaves(t)

    max_leaf = max(abs(v) for v in all_leaves) if all_leaves else 1.0
    leaf_scale = max_leaf / 127.0 if max_leaf > 0 else 1.0

    # Flatten each tree into array of nodes (max_nodes per tree = 31 for depth 4)
    feat_map = {f"f{i}": i for i in range(len(FEATURES))}
    flat_trees = []
    max_nodes = 0
    for t in parsed_trees:
        nodes = {}

        def assign_idx(node, idx):
            if "leaf" in node:
                q_leaf = int(np.clip(np.round(node["leaf"] / leaf_scale), -127, 127))
                nodes[idx] = (-1, 0, q_leaf, -1, -1)
            else:
                f_idx = feat_map[node["split"]]
                # Fixed-point x100 threshold (int16_t)
                thresh_q = int(np.clip(np.round(float(node["split_condition"]) * 100.0), -32767, 32767))
                yes_id = node["yes"]
                no_id = node["no"]
                ch_map = {c["nodeid"]: c for c in node["children"]}
                l_idx = 2 * idx + 1
                r_idx = 2 * idx + 2
                nodes[idx] = (f_idx, thresh_q, 0, l_idx, r_idx)
                assign_idx(ch_map[yes_id], l_idx)
                assign_idx(ch_map[no_id], r_idx)

        assign_idx(t, 0)
        n_len = max(nodes.keys()) + 1
        max_nodes = max(max_nodes, n_len)
        flat_trees.append(nodes)

    # Simulate INT8 inference in Python for parity check
    def predict_int8(X_arr):
        preds = np.full(len(X_arr), base_score, dtype=np.float64)
        X_q = np.clip(np.round(X_arr * 100.0), -32767, 32767).astype(np.int32)
        for t_nodes in flat_trees:
            for row_i in range(len(X_arr)):
                idx = 0
                while True:
                    f_idx, thresh_q, q_leaf, l_idx, r_idx = t_nodes[idx]
                    if f_idx < 0:
                        preds[row_i] += q_leaf * leaf_scale
                        break
                    if X_q[row_i, f_idx] < thresh_q:
                        idx = l_idx
                    else:
                        idx = r_idx
        return preds

    y_int8 = predict_int8(X_te)
    mae_parity = float(mean_absolute_error(y_float, y_int8))
    r2_float = float(r2_score(y_te, y_float))
    r2_int8 = float(r2_score(y_te, y_int8))
    rmse_int8 = float(np.sqrt(mean_squared_error(y_te, y_int8)))

    # Write C++ header
    lines = [
        "#ifndef ATMOS_GBDT_MODEL_INT8_H",
        "#define ATMOS_GBDT_MODEL_INT8_H",
        "",
        "#include <stdint.h>",
        "",
        f"#define GBDT_NUM_TREES {len(flat_trees)}",
        f"#define GBDT_MAX_NODES {max_nodes}",
        f"#define GBDT_NUM_FEATURES {len(FEATURES)}",
        f"static const float GBDT_BASE_SCORE = {base_score:.6f}f;",
        f"static const float GBDT_LEAF_SCALE = {leaf_scale:.8f}f;",
        "",
        "typedef struct {",
        "    int8_t  feature_idx;  // -1 indicates leaf node",
        "    int16_t threshold_q;  // fixed-point feature * 100",
        "    int8_t  leaf_q;       // quantized leaf weight",
        "    int8_t  left_idx;",
        "    int8_t  right_idx;",
        "} GbdtNodeInt8;",
        "",
        f"static const GbdtNodeInt8 GBDT_TREES[GBDT_NUM_TREES][GBDT_MAX_NODES] = {{",
    ]

    for t_idx, t_nodes in enumerate(flat_trees):
        lines.append(f"    {{ // Tree {t_idx}")
        for n_idx in range(max_nodes):
            tup = t_nodes.get(n_idx, (-1, 0, 0, -1, -1))
            lines.append(f"        {{{tup[0]}, {tup[1]}, {tup[2]}, {tup[3]}, {tup[4]}}},")
        lines.append("    },")

    lines.extend([
        "};",
        "",
        "inline float gbdt_predict_int8(const int16_t features_q[GBDT_NUM_FEATURES]) {",
        "    int32_t acc_q = 0;",
        "    for (int t = 0; t < GBDT_NUM_TREES; ++t) {",
        "        int idx = 0;",
        "        while (idx >= 0 && idx < GBDT_MAX_NODES) {",
        "            const GbdtNodeInt8& node = GBDT_TREES[t][idx];",
        "            if (node.feature_idx < 0) {",
        "                acc_q += (int32_t)node.leaf_q;",
        "                break;",
        "            }",
        "            idx = (features_q[node.feature_idx] < node.threshold_q) ? node.left_idx : node.right_idx;",
        "        }",
        "    }",
        "    float pred = GBDT_BASE_SCORE + ((float)acc_q) * GBDT_LEAF_SCALE;",
        "    return (pred < 0.0f) ? 0.0f : pred;",
        "}",
        "",
        "#endif // ATMOS_GBDT_MODEL_INT8_H",
        "",
    ])

    with open(OUT_HEADER, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    mem_bytes = len(flat_trees) * max_nodes * 6
    print(f"Exported {OUT_HEADER} ({len(flat_trees)} trees x {max_nodes} nodes, ~{mem_bytes} bytes)")
    print(f"Unseen RT03 Float32 R2={r2_float:.4f} | INT8 R2={r2_int8:.4f} | INT8 RMSE={rmse_int8:.4f}")
    print(f"Float32 vs INT8 parity MAE={mae_parity:.5f} ug/m3")


if __name__ == "__main__":
    export_model()
