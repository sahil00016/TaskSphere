@echo off
REM Setup environment variables for Supabase connection

REM Project ID and region from Supabase
set SUPABASE_PROJECT_ID=ekbwoluspgcuxpsdrifv
set SUPABASE_REGION=ap-southeast-1

REM Password you set when creating the project (URL encoded for special chars)
set SUPABASE_PASSWORD=TaskSphere%%40016

REM Set the database connection URL - Note the different host format
set DATABASE_URL=postgresql://postgres:%SUPABASE_PASSWORD%@%SUPABASE_PROJECT_ID%.supabase.co:5432/postgres

REM Echo the connection string to verify
echo Database connection string set to: %DATABASE_URL%

REM Run your command (e.g., tests)
echo Ready to run tests with Supabase connection!