@echo off
echo Setting up TaskSphere with Supabase integration...

REM Create a virtual environment if it doesn't exist
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate the virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip to the latest version
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies from requirements_supabase.txt
echo Installing dependencies with Supabase support...
pip install -r requirements_supabase.txt

REM Set Supabase environment variables
call setup_supabase_env.bat

REM Set connection mode to use Supabase API
set CONNECTION_MODE=supabase_api

echo.
echo ================================================================================
echo TaskSphere Supabase Environment Setup Complete
echo ================================================================================
echo.
echo The following components have been set up:
echo   1. Python virtual environment (venv)
echo   2. Required dependencies including Supabase libraries
echo   3. Environment variables for Supabase connection
echo.
echo Usage:
echo   - Run tests with: pytest
echo   - Run specific tests with: pytest tests/path_to_test.py
echo   - Run the test_supabase_crud.py with: python test_supabase_crud.py
echo.
echo To deactivate the virtual environment when done, type: deactivate
echo.

pause