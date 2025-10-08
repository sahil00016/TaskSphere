@echo off
echo TaskSphere API Tests with SQLite
echo ======================================
echo.

REM Set environment variables for SQLite testing
set USE_SQLITE_FOR_TESTS=true
set USE_SUPABASE=false

echo Running API tests with SQLite...

REM Check if a specific test is provided
if "%1"=="" (
    echo Running all API tests with verbose output...
    python -m pytest tests/api -v
) else (
    echo Running specific test: %1
    python -m pytest %1 -v
)

REM Display the test result
if %errorlevel% equ 0 (
    echo.
    echo Tests passed successfully!
) else (
    echo.
    echo Tests failed with exit code %errorlevel%
)

echo.
echo API tests completed!
pause