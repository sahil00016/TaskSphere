@echo off
REM Setup script for TaskSphere with Supabase API integration
echo TaskSphere Supabase API Setup Script
echo =====================================
echo.

REM Set Supabase project details
set SUPABASE_PROJECT_ID=ymuipfjtursvzmwyyscx
set SUPABASE_URL=https://%SUPABASE_PROJECT_ID%.supabase.co
set SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InltdWlwZmp0dXJzdnptd3l5c2N4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk4MTY5NTcsImV4cCI6MjA3NTM5Mjk1N30.KIM_RQa8X8PRjjHXlAMPNqeqdPcPcJA12ZpnWQ0ckdM

echo Setting up environment variables for Supabase API...
echo Project ID: %SUPABASE_PROJECT_ID%

REM Set environment variables for both direct PostgreSQL and API access
set DATABASE_URL=postgresql://postgres:TaskSphere016@%SUPABASE_PROJECT_ID%.supabase.co:5432/postgres
set TEST_DATABASE_URL=%DATABASE_URL%
set CONNECTION_MODE=supabase_api

echo Database URL: %DATABASE_URL%
echo Supabase API URL: %SUPABASE_URL%
echo Connection Mode: %CONNECTION_MODE%
echo.

REM Create persistent environment variables
echo Setting persistent environment variables...
setx DATABASE_URL "%DATABASE_URL%"
setx TEST_DATABASE_URL "%DATABASE_URL%"
setx SUPABASE_URL "%SUPABASE_URL%"
setx SUPABASE_KEY "%SUPABASE_KEY%"
setx CONNECTION_MODE "%CONNECTION_MODE%"
echo Environment variables set!
echo.

echo Testing Supabase API connection...
python scripts\test_supabase_api.py
echo.

echo TaskSphere Supabase API setup complete!
echo.
echo Next Steps:
echo 1. Try the API demo: python scripts\supabase_api_demo.py
echo 2. Update your application to use the Supabase adapter
echo 3. Run your tests with the new connection
echo.
pause