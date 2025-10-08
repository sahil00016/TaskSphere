@echo off
echo TaskSphere API Tests with SQLite
echo ======================================
echo.

REM Set environment variables for SQLite testing
set USE_SQLITE_FOR_TESTS=true
set USE_SUPABASE=false

echo Running Task API tests with SQLite...
python -m pytest tests/api/test_tasks.py -v

echo.
echo Task API tests completed!
pause