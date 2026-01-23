@echo off
cd /d "%~dp0"
echo Activating virtual environment...
if exist venv\Scripts\activate (
    call venv\Scripts\activate
) else (
    echo venv not found, assuming global python or user to handle env.
)

echo Uninstalling conflicting jwt package...
pip uninstall -y jwt

echo Installing correct PyJWT and Flask...
pip install PyJWT Flask

echo.
echo Verifying fix...
python verify_jwt.py

pause
