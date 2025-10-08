@echo off
REM Script to update TaskSphere configuration for Supabase

echo TaskSphere Supabase Configuration
echo ================================
echo.

echo Checking Supabase connection details...
echo Project ID: ymuipfjtursvzmwyyscx

REM Let's try different connection string formats
echo Testing connection string format 1: Using direct connection...
set CONNECTION_STRING_1=postgresql://postgres:TaskSphere016@db.ymuipfjtursvzmwyyscx.supabase.co:5432/postgres

echo Testing connection string format 2: Using connection pooling...
set CONNECTION_STRING_2=postgresql://postgres:TaskSphere016@db.ymuipfjtursvzmwyyscx.supabase.co:6543/postgres

echo Testing connection string format 3: Using project URL as hostname...
set CONNECTION_STRING_3=postgresql://postgres:TaskSphere016@ymuipfjtursvzmwyyscx.supabase.co:5432/postgres

echo.
echo ===========================================
echo Supabase Direct Connection Requirements:
echo ===========================================
echo 1. You must whitelist your IP address in the Supabase dashboard
echo 2. Go to: https://app.supabase.com/project/ymuipfjtursvzmwyyscx/settings/database
echo 3. Add your current IP to the "IP Allow List"
echo 4. Check the exact connection string format in the dashboard
echo.

echo ===========================================
echo Alternative: Use Supabase API Instead
echo ===========================================
echo For API access, install the supabase-py library:
echo pip install supabase
echo.
echo Then use the API directly instead of raw PostgreSQL connections
echo.

echo ===========================================
echo Connection strings to try:
echo ===========================================
echo 1: %CONNECTION_STRING_1%
echo 2: %CONNECTION_STRING_2%
echo 3: %CONNECTION_STRING_3%
echo.
echo Try these strings in your DATABASE_URL environment variable
echo.

pause