@echo off
echo TaskSphere API Tests with SQLite
echo ======================================
echo.

REM Set Supabase environment variable to false for testing with SQLite
set USE_SUPABASE=false

echo Running Task API tests...
python -m pytest tests/api/test_tasks.py -v

echo.
echo Task API tests completed!
pause