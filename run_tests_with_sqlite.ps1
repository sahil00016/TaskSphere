Write-Host "TaskSphere API Tests with SQLite" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""

# Set environment variables for SQLite testing
$env:USE_SQLITE_FOR_TESTS = "true"
$env:USE_SUPABASE = "false"

Write-Host "Running Task API tests with SQLite..." -ForegroundColor Cyan
python -m pytest tests/api/test_tasks.py -v

Write-Host ""
Write-Host "Task API tests completed!" -ForegroundColor Green
pause