# TaskSphere Supabase Integration

This folder contains the implementation of the Supabase adapter for TaskSphere, allowing the application to work with both SQLAlchemy and Supabase backends.

## Components Implemented

### Database Adapters

- **DatabaseAdapter** (`app/db/supabase_adapter.py`): General-purpose adapter for database operations.
- **TaskSupabase** (`app/db/crud/task_supabase.py`): CRUD operations for tasks.
- **WorkflowSupabase** (`app/db/crud/workflow_supabase.py`): CRUD operations for workflows.
- **UserSupabase** (`app/db/crud/user_supabase.py`): CRUD operations for users.
- **AuthAdapter** (`app/db/auth_adapter.py`): Authentication operations selector for SQLAlchemy or Supabase.

### Authentication Integration

- Modified `app/api/dependencies.py` to support both SQLAlchemy and Supabase authentication.
- Modified `app/api/routes/auth.py` to use the AuthAdapter.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements_supabase.txt
   ```

2. Run the setup script:
   ```
   setup_supabase_complete.bat
   ```

3. Set environment variables:
   - `USE_SUPABASE=true` to use Supabase backend
   - `SUPABASE_URL` for your Supabase instance URL
   - `SUPABASE_KEY` for your Supabase API key

## Testing

### Test CRUD Operations

Run the CRUD test script to test Task and Workflow operations:
```
python test_supabase_crud.py
```

Or use the batch file:
```
run_crud_test.bat
```

### Test Authentication

Run the authentication test script:
```
python test_supabase_auth.py
```

Or use the batch file:
```
run_auth_test.bat
```

### Run All Tests

To run all tests in sequence:
```
run_all_tests.bat
```

## Schema Notes

- SQLAlchemy models and Supabase tables may have slight schema differences.
- The `DatabaseAdapter` automatically filters fields that don't exist in the Supabase schema.

## Authentication Notes

- Authentication uses JWT tokens with the OAuth2 password flow.
- The `AuthAdapter` selects the appropriate backend based on the `USE_SUPABASE` environment variable.
- Both backends use the same token generation and validation code.