@echo off
echo TaskSphere Supabase Integration Test Suite
echo ======================================
echo.

REM Set Supabase environment variable
set USE_SUPABASE=true

echo Running CRUD tests for Task and Workflow...
python test_supabase_crud.py

echo.
echo Running Authentication tests...
python test_supabase_auth.py

echo.
echo All tests completed!
pause