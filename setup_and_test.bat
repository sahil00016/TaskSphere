@echo off
REM Setup and Test Script for TaskSphere with Supabase

echo TaskSphere Setup and Test
echo ========================
echo.

REM Set Supabase credentials
set SUPABASE_PROJECT_ID=ymuipfjtursvzmwyyscx
set SUPABASE_PASSWORD=TaskSphere016
set DATABASE_URL=postgresql://postgres:%SUPABASE_PASSWORD%@%SUPABASE_PROJECT_ID%.supabase.co:5432/postgres
set TEST_DATABASE_URL=%DATABASE_URL%

echo Setting up environment variables...
echo Database URL: %DATABASE_URL%
echo.

REM Test the connection
echo Testing database connection...
python scripts\test_connection.py
if %ERRORLEVEL% NEQ 0 (
    echo Connection test failed!
    echo Please check your network connectivity and credentials.
    goto :end
)
echo.

REM Initialize the database
echo Initializing database tables...
python scripts\init_db.py
if %ERRORLEVEL% NEQ 0 (
    echo Database initialization failed!
    goto :end
)
echo.

REM Run the tests
echo Running API tests...
python -m pytest tests/api/test_tasks.py -v
echo.

echo All tasks completed!
echo If all tests pass, your TaskSphere application is properly configured with Supabase.

:end
pause