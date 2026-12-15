# Simon Sayz VST3 Source Files
add_library(simon_sayz_vst3 STATIC
    core/simon_sayz_full_vst3.cpp
    presets/preset_loader.cpp
)

target_include_directories(simon_sayz_vst3 PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}
)

# Add VST3 plugin as shared library (DLL on Windows)
add_library(vst3 SimonSayzVST3.dll MODULE
    core/simon_sayz_full_vst3.cpp
)

target_include_directories(vst3 PUBLIC
    ${CMAKE_CURRENT_SOURCE_DIR}
)
