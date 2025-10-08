@echo off
REM Test Supabase connection with properly encoded credentials

echo Testing Supabase connection...
echo Project ID: ekbwoluspgcuxpsdrifv

REM Correctly URL-encode the password (@ becomes %40)
set SUPABASE_PASSWORD=TaskSphere%%40016
set SUPABASE_PROJECT_ID=ekbwoluspgcuxpsdrifv

REM Set connection string with explicit encoding
set CONNECTION_STRING=postgresql://postgres:%SUPABASE_PASSWORD%@%SUPABASE_PROJECT_ID%.supabase.co:5432/postgres

echo Connection string: %CONNECTION_STRING%

echo.
echo Running connection test...
python -c "import psycopg2; conn = psycopg2.connect('%CONNECTION_STRING%'); cursor = conn.cursor(); cursor.execute('SELECT 1'); result = cursor.fetchone(); print(f'Connection successful! Result: {result[0]}'); conn.close()"

echo.
echo If you see "Connection successful!" above, your credentials are working.
echo If you see an error, there might be an issue with the credentials or network connectivity.

pause