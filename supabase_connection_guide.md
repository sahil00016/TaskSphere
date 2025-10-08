# Enabling Direct Database Access in Supabase

To allow your application to connect directly to the PostgreSQL database in Supabase, you need to configure your project settings:

## Steps to Enable Direct PostgreSQL Access

1. **Log in to Supabase Dashboard**
   - Go to https://app.supabase.com/
   - Select your TaskSphere project

2. **Enable Database Access**
   - Go to Project Settings → Database
   - Scroll down to "Connection Pooling" or "Connection Settings"
   - Make sure "Connection Pooling" is enabled
   - Note down the connection string format

3. **Add Your IP Address to Allowlist**
   - Go to Project Settings → Database → Network Restrictions
   - Click "Add Network Request"
   - Add your current IP address or use CIDR notation for a range
   - Use a descriptive name like "Development Machine"
   - Save the changes

4. **Get Your Current IP Address**
   - You can find your current public IP address by visiting:
     - https://whatismyipaddress.com/
     - Or simply search "what is my IP" on Google

5. **Test Connection with Modified URL**
   - For Supabase, the connection URL format should be:
     ```
     postgresql://postgres:password@db.ymuipfjtursvzmwyyscx.supabase.co:5432/postgres
     ```
   - Notice the "db." prefix before the project ID (this is important!)

## Common Issues

1. **Missing "db." Prefix**
   - Direct PostgreSQL connections require the "db." prefix:
   - Correct: `db.ymuipfjtursvzmwyyscx.supabase.co`
   - Incorrect: `ymuipfjtursvzmwyyscx.supabase.co` (this is for HTTP API access)

2. **IP Not in Allowlist**
   - Error message: "no pg_hba.conf entry for host"
   - Solution: Add your current IP address to the database settings

3. **Connection Timeout**
   - Error message: "connection timeout"
   - Potential causes:
     - Firewall blocking outbound connections on port 5432
     - Network latency issues
     - Wrong hostname format

## Using Connection Pooling

For better performance, you can use the connection pooling URL:
```
postgresql://postgres:password@db.ymuipfjtursvzmwyyscx.supabase.co:6543/postgres
```

Note that this uses port 6543 instead of 5432.