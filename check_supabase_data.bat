@echo off
echo Checking Supabase Database Tables...

REM Set Supabase as the connection mode
set CONNECTION_MODE=supabase_api

REM Run the check script
python check_supabase_data.py

echo.
echo Check complete.
pause