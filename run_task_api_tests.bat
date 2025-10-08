@echo off
echo TaskSphere Task API Tests with Supabase
echo ======================================
echo.

REM Set Supabase environment variable
set USE_SUPABASE=true

echo Running Task API tests...
python -m pytest tests/api/test_tasks.py -v

echo.
echo Task API tests completed!
pause