@echo off
echo Running Supabase CRUD Operations Test...

REM Set Supabase as the connection mode
set CONNECTION_MODE=supabase_api

REM Run the test script
python test_supabase_crud.py

echo.
echo Test complete.
pause