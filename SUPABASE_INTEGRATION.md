# TaskSphere + Supabase Integration Guide

This guide explains how to fully integrate your TaskSphere application with Supabase.

## Setup Completed

✅ Supabase API connection is working  
✅ Environment variables have been configured  
✅ Basic adapter layer has been created  

## Required Files

1. **Supabase API Demo**: `scripts/supabase_api_demo.py`
   - Demonstrates basic operations with the Supabase API

2. **Database Adapter**: `app/db/supabase_adapter.py`
   - Provides a consistent interface for both direct PostgreSQL and API access

3. **Setup Scripts**:
   - `setup_supabase_api.bat` - Sets up environment for API usage
   - `setup_supabase.bat` - Attempts direct PostgreSQL connection (less reliable)

4. **Testing Scripts**:
   - `scripts/test_supabase_api.py` - Tests the API connection
   - `scripts/test_connection.py` - Tests direct PostgreSQL connection

## Next Steps to Complete Integration

1. **Create Supabase Database Tables**

   You can create the tables directly in the Supabase dashboard:
   
   ```sql
   -- Organizations Table
   CREATE TABLE IF NOT EXISTS organizations (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       name TEXT NOT NULL,
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
       updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Users Table
   CREATE TABLE IF NOT EXISTS users (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       email TEXT UNIQUE NOT NULL,
       name TEXT,
       password_hash TEXT NOT NULL,
       org_id UUID REFERENCES organizations(id),
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
       updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Workflows Table
   CREATE TABLE IF NOT EXISTS workflows (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       name TEXT NOT NULL,
       description TEXT,
       user_id UUID REFERENCES users(id),
       org_id UUID REFERENCES organizations(id),
       is_active BOOLEAN DEFAULT TRUE,
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
       updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Tasks Table
   CREATE TABLE IF NOT EXISTS tasks (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       name TEXT NOT NULL,
       description TEXT,
       workflow_id UUID REFERENCES workflows(id),
       type TEXT NOT NULL,
       config JSONB NOT NULL DEFAULT '{}',
       order_index INTEGER NOT NULL,
       is_active BOOLEAN DEFAULT TRUE,
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
       updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Logs Table
   CREATE TABLE IF NOT EXISTS workflow_logs (
       id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
       workflow_id UUID REFERENCES workflows(id),
       task_id UUID REFERENCES tasks(id),
       status TEXT NOT NULL,
       message TEXT,
       data JSONB,
       created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );
   ```

2. **Update the Database Layer**

   Replace direct SQLAlchemy calls in your CRUD operations with the `DatabaseAdapter`:

   ```python
   from app.db.supabase_adapter import DatabaseAdapter

   def get_task(db, task_id):
       adapter = DatabaseAdapter(db)
       return adapter.get_item("tasks", task_id)
   
   def create_task(db, task_data):
       adapter = DatabaseAdapter(db)
       return adapter.create_item("tasks", task_data)
   ```

3. **Update API Routes**

   Ensure your API routes use the adapter instead of direct SQLAlchemy models:

   ```python
   @router.post("/", response_model=schemas.Task)
   def create_task(
       task: schemas.TaskCreate, 
       db: Session = Depends(get_db)
   ):
       adapter = DatabaseAdapter(db)
       return adapter.create_item("tasks", task.dict())
   ```

4. **Run Tests with API Mode**

   To run tests with the Supabase API:

   ```bash
   set CONNECTION_MODE=supabase_api
   pytest tests/api/test_tasks.py -v
   ```

## Supabase Configuration Best Practices

1. **API Keys**:
   - Keep your API keys secure and never expose them in client-side code
   - Use environment variables in production

2. **Row-Level Security**:
   - Set up RLS policies in Supabase for production security
   - Example: `CREATE POLICY "Users can only see their own organization's data" ON tasks FOR SELECT USING (org_id = auth.jwt() -> 'org_id');`

3. **Authentication**:
   - Consider using Supabase Auth instead of custom auth
   - Provides social logins, MFA, and other features

4. **Performance**:
   - Use fewer, larger requests instead of many small ones
   - Enable connection pooling for direct PostgreSQL connections

## Testing the Integration

1. Run the setup script:
   ```bash
   .\setup_supabase_api.bat
   ```

2. Test the API demo:
   ```bash
   python scripts\supabase_api_demo.py
   ```

3. Run your application tests:
   ```bash
   set CONNECTION_MODE=supabase_api
   pytest tests/api/test_tasks.py -v
   ```

## Troubleshooting

- **API Key Issues**: Verify the key in the Supabase dashboard
- **Table Not Found**: Create the tables in the Supabase SQL editor
- **Permission Errors**: Check your RLS policies
- **Timeout Errors**: Try smaller batch sizes for large operations