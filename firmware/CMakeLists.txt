cmake_minimum_required(VERSION 3.16)
project(atmos_v2_firmware LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include_directories(${CMAKE_CURRENT_SOURCE_DIR}/include)

add_executable(test_gbdt_edge test/test_gbdt_edge.cpp)
