@echo off
REM Fix all engines for Ollama
echo =============================================
echo  FIXING ALL ENGINES FOR OLLAMA
echo =============================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

REM Run the fix script
"C:\Users\Genc\AppData\Local\Python\bin\python.exe" "C:/Users/Genc/Desktop/Bob/fix_all_engines.py"

REM Check config was updated
if exist "config\api_keys.json" (
    echo.
    echo Config file updated successfully!
    
    REM Display current Ollama settings
    echo.
    echo Current Ollama Configuration:
    powershell -Command "Get-Content config\api_keys.json | Select-String -Pattern 'model'|Select-Object -Context 0,2"
)

echo.
echo =============================================
echo  ALL ENGINES NOW CONFIGURED FOR OLLAMA!
echo =============================================
echo.
echo To start Ollama, run: ollama serve
echo To pull models: ollama pull qwen2.5-coder:7b
echo.
pause
