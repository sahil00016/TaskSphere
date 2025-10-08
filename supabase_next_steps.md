# TaskSphere Supabase Integration

## Direct Connection Issues

We've identified that the direct PostgreSQL connection to Supabase is having issues:

1. DNS resolution problems with the `db.ymuipfjtursvzmwyyscx.supabase.co` hostname
2. Connection timeouts when attempting to connect to port 5432
3. IP address allowlist requirements

## Recommended Solutions

### Option 1: Update Supabase Settings (For Direct PostgreSQL)

1. Log in to your [Supabase Dashboard](https://app.supabase.com/project/ymuipfjtursvzmwyyscx/settings/database)
2. Go to Project Settings → Database → Network Settings
3. Add your current IP address to the "IP Allow List"
4. Find the exact connection string format from the dashboard
5. Test the connection with the string provided in the dashboard

### Option 2: Switch to Supabase API (Recommended)

Instead of direct PostgreSQL connections, use the Supabase REST API:

1. Install the Supabase client: `pip install supabase`
2. Get your anon key from the Supabase dashboard
3. Update your application to use the Supabase client

Example code:
```python
from supabase import create_client, Client

url = "https://ymuipfjtursvzmwyyscx.supabase.co"
key = "your-anon-key-from-dashboard"
supabase: Client = create_client(url, key)

# Example: Get all tasks
response = supabase.table("tasks").select("*").execute()
tasks = response.data
```

## Next Steps

1. Get your anon key from the Supabase dashboard
2. Run the API test script: `python scripts/test_supabase_api.py` (after adding your key)
3. Decide which approach you want to use
4. Update your application configuration accordingly

We've created several files to help you:
- `supabase_connection_guide.md`: Guide for direct PostgreSQL connections
- `supabase_connection_options.md`: Detailed comparison of connection methods
- `scripts/test_supabase_api.py`: Script to test the REST API connection

Let me know which approach you prefer, and I'll help you implement it fully.