@echo off
REM Setup script for TaskSphere with new Supabase connection
echo TaskSphere Setup Script
echo ======================
echo.

REM Set Supabase project ID
set SUPABASE_PROJECT_ID=ymuipfjtursvzmwyyscx

echo Setting up environment variables for Supabase connection...
echo Project ID: %SUPABASE_PROJECT_ID%

REM Set environment variables with correct connection string format
set SUPABASE_PASSWORD=TaskSphere016
set SUPABASE_API_URL=https://%SUPABASE_PROJECT_ID%.supabase.co

echo IMPORTANT: For direct PostgreSQL access, you need to:
echo 1. Enable direct database connections in your Supabase dashboard
echo 2. Add your current IP address to the allowed IP list in database settings
echo.

REM Set up PostgreSQL connection string - using HTTP API for now
set DATABASE_URL=postgresql://postgres:%SUPABASE_PASSWORD%@%SUPABASE_PROJECT_ID%.supabase.co:5432/postgres
set TEST_DATABASE_URL=%DATABASE_URL%

echo Database URL: %DATABASE_URL%
echo Supabase API URL: %SUPABASE_API_URL%
echo.

REM Create persistent environment variables
echo Setting persistent environment variables...
setx DATABASE_URL "%DATABASE_URL%"
setx TEST_DATABASE_URL "%DATABASE_URL%"
setx SUPABASE_URL "%SUPABASE_API_URL%"
setx SUPABASE_KEY "your-anon-key-here"  
echo Environment variables set!
echo.

echo IMPORTANT: For direct database access, please update your Supabase settings!
echo Visit: https://app.supabase.com/project/%SUPABASE_PROJECT_ID%/settings/database
echo Add your current IP address to the IP Allow List.
echo.

echo TaskSphere setup script completed!
echo Review the Supabase connection guide: supabase_connection_guide.md
echo.
pause