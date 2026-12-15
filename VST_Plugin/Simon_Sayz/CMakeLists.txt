# CMakeLists.txt for Simon Sayz VST3 Plugin
cmake_minimum_required(VERSION 3.15)
project(SimonSayzVST3 VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# VST3 SDK paths
set(VST_SDK_ROOT "$ENV:ProgramFiles\VST3_SDK" DEFAULT_VALUE "")

include_directories(
    "${VST_SDK_ROOT}\VST3.sdk\include"
    "${VST_SDK_ROOT}\vst3\common\include"
    "${VST_SDK_ROOT}\base\include"
    "${VST_SDK_ROOT}\midi\include"
)

add_subdirectory(src)
