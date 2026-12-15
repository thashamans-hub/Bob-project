@echo off
REM Build script for Simon Sayz VST3 Plugin

echo ========================================
echo Simon Sayz VST3 - Windows Build Script
echo ========================================

REM Check if CMake is installed
where cmake >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: CMake is not installed!
    echo Please install CMake from https://cmake.org/download/
    pause
    exit /b 1
)

REM Check if Visual Studio Build Tools are installed
where cl >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Visual Studio Build Tools not found!
    echo Please install "Desktop Development with C++" from Visual Studio Build Tools
    pause
    exit /b 1
)

echo Creating build directory...
mkdir build\Release 2>nul
cd build\Release

echo Running CMake configuration...
cmake -G "Visual Studio 17 Win64" ^
    -DCMAKE_BUILD_TYPE=Release ^
    -DVST_SDK_ROOT="C:\Program Files\VST3_SDK" ^
    ..

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: CMake configuration failed!
    cd....\..
    pause
    exit /b 1
)

echo Building plugin...
cmake --build . --config Release --target SimonSayzVST3.dll

if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Build failed!
    cd....\..
    pause
    exit /b 1
)

echo ========================================
echo Build complete!
echo DLL location: build\Release\SimonSayzVST3.dll
echo ========================================
cd....\..

pause
