# Supabase Connection Options for TaskSphere

There are two main ways to connect to Supabase from your application:

## Option 1: REST API (Recommended for External Access)

The REST API is the recommended way to access your Supabase database from external applications. It's:
- Secure: Protected by your API keys
- Simple: Works over HTTP
- Accessible: Not blocked by firewalls that may block PostgreSQL port

### Connection Details
- URL: `https://ymuipfjtursvzmwyyscx.supabase.co`
- Requires: anon key from your Supabase dashboard
- Best for: Web applications, mobile apps, most use cases

### Code Example
```python
import os
from supabase import create_client, Client

# Set these in your environment or in your code
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://ymuipfjtursvzmwyyscx.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "your-anon-key-here")

# Initialize the Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Example: Select data from a table
response = supabase.table("users").select("*").execute()
print(response.data)
```

## Option 2: Direct PostgreSQL Connection

Direct PostgreSQL connections are useful when:
- You need raw SQL access
- You're running migrations
- You want to use SQL-specific features

### Connection Requirements
1. Your IP address must be added to the Supabase IP Allow List
2. You need to use the correct database connection string from your dashboard
3. Port 5432 or 6543 (for connection pooling) must not be blocked by firewalls

### Connection String
The correct connection string format depends on your Supabase configuration. Check your dashboard for the exact format, but it's usually one of:

```
# Direct connection:
postgresql://postgres:password@db.ymuipfjtursvzmwyyscx.supabase.co:5432/postgres

# Connection pooling:
postgresql://postgres:password@db.ymuipfjtursvzmwyyscx.supabase.co:6543/postgres
```

### Troubleshooting
If direct PostgreSQL connections fail:
1. Verify your IP is in the IP Allow List
2. Check if your network allows outbound connections on ports 5432/6543
3. Try both hostname formats (with and without "db." prefix)
4. Test using a PostgreSQL client like pgAdmin or psql
5. Check the exact connection string format in your Supabase dashboard

## Which Option Should You Use?

For TaskSphere, we recommend:
- **Development/Testing**: Use the REST API approach for simplicity
- **Production**: Use the REST API approach for security and reliability

If you specifically need direct SQL access, follow the additional setup steps in the Supabase dashboard to enable direct database connections.