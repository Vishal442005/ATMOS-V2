#include <cassert>
#include <cmath>
#include <cstdio>
#include "gbdt_model_int8.h"

static void build_features_q(float raw_pm25, float temp_c, float rh_pct, float hour, int16_t out_q[GBDT_NUM_FEATURES]) {
    float rh_eff = std::fmin(std::fmax(rh_pct, 1.0f), 98.0f);
    float hanel_gf = 1.0f / (1.0f - rh_eff / 100.0f);
    float gamma = std::log(rh_eff / 100.0f) + (17.625f * temp_c) / (243.04f + temp_c);
    float dew_c = (243.04f * gamma) / (17.625f - gamma);
    float dew_dep = temp_c - dew_c;
    float ang = 2.0f * 3.14159265f * (hour / 24.0f);
    float f[GBDT_NUM_FEATURES] = {raw_pm25, hanel_gf, rh_eff, temp_c, dew_dep, std::sin(ang), std::cos(ang)};
    for (int i = 0; i < GBDT_NUM_FEATURES; ++i) {
        out_q[i] = static_cast<int16_t>(std::lround(f[i] * 100.0f));
    }
}

int main() {
    // 1. Test singularity-free Hanel clamping at RH = 100%
    int16_t q_sat[GBDT_NUM_FEATURES];
    build_features_q(10.0f, 24.0f, 100.0f, 6.0f, q_sat);
    float pred_sat = gbdt_predict_int8(q_sat);
    assert(std::isfinite(pred_sat) && pred_sat >= 0.0f);
    assert(q_sat[2] == 9800); // rh_eff clamped to 98.00%
    assert(q_sat[1] == 5000); // hanel_gf = 50.00

    // 2. Test monotonic response to raw_pm25
    int16_t q_low[GBDT_NUM_FEATURES], q_high[GBDT_NUM_FEATURES];
    build_features_q(2.0f, 25.0f, 65.0f, 12.0f, q_low);
    build_features_q(20.0f, 25.0f, 65.0f, 12.0f, q_high);
    float p_low = gbdt_predict_int8(q_low);
    float p_high = gbdt_predict_int8(q_high);
    assert(p_high >= p_low);

    // 3. Verify power arithmetic (23.0 s active / 60.0 s period)
    double i_norm = (265.0 * 15.0 + 280.0 * 5.0 + 125.0 * 3.0 + 0.015 * 37.0) / 60.0;
    double i_eco  = (265.0 * 15.0 + 280.0 * 5.0 + 125.0 * 3.0 + 0.015 * 157.0) / 180.0;
    assert(std::fabs(i_norm - 95.8425) < 0.01);
    assert(std::fabs(i_eco  - 31.9575) < 0.01);

    std::printf("PASS: sat=%.2f, p_low=%.2f <= p_high=%.2f, I_norm=%.2f mA, I_eco=%.2f mA\n",
                pred_sat, p_low, p_high, i_norm, i_eco);
    return 0;
}
