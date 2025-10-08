@echo off
REM This script sets up the Supabase environment and initializes the database

echo Setting up Supabase environment...
call setup_supabase_env.bat

echo Creating necessary directories...
if not exist "scripts" mkdir scripts

echo Initializing database...
python scripts/init_db.py

echo Setup complete!