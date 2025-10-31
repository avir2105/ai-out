# 🔑 Get Your Supabase Service Key

## The Issue

Your backend needs the **service role key** to bypass Row Level Security (RLS) policies. Currently, your `backend/.env` has the anon key for both:

```env
SUPABASE_KEY=eyJh...            # Anon key (correct) ✅
SUPABASE_SERVICE_KEY=eyJh...    # Also anon key (WRONG) ❌
```

---

## 📋 Quick Fix: Get Service Key

### Step 1: Go to Supabase Dashboard

1. Open: https://supabase.com/dashboard
2. Select your project: **txickomwpuqpwnpidkie**

### Step 2: Navigate to API Settings

1. Click **Settings** (⚙️) in left sidebar
2. Click **API**

### Step 3: Copy Service Role Key

You'll see two keys:

- **anon** / **public** key (restricted by RLS)
- **service_role** key (bypasses RLS) ← **You need this one!**

**Copy the `service_role` key** (it's much longer than the anon key)

### Step 4: Update Your `.env`

Open `backend/.env` and replace the `SUPABASE_SERVICE_KEY` value:

```env
# backend/.env

# Keep this as is (anon key)
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR4aWNrb213cHVxcHducGlka2llIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjA5NDk1MjIsImV4cCI6MjA3NjUyNTUyMn0.g9nMIQgL6K3GOoiyKm-O2iwdvGNIipKr4AxlNmDQcg0

# Replace with your ACTUAL service_role key from Supabase
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBh...YOUR_ACTUAL_SERVICE_KEY_HERE
```

⚠️ **The service key starts with `eyJ...` and is MUCH longer than the anon key**

### Step 5: Restart Backend

```bash
# Stop backend (Ctrl+C in terminal)
# Then start again
cd backend
python main.py
```

---

## ✅ Verify It Works

After updating and restarting, try onboarding again:

1. Frontend should call `/api/auth/create-user`
2. Backend logs should show:
   ```
   ✅ Supabase client initialized with service key
   ✅ POST /api/auth/create-user - 200 OK
   ```
3. No more "violates row-level security policy" errors!

---

## 🔒 Security Note

**The service key is powerful** - it bypasses all RLS policies!

- ✅ **DO** use it in backend (secure server)
- ❌ **DON'T** use it in frontend (exposed to users)
- ❌ **DON'T** commit it to public repositories

For frontend, keep using the anon key (`VITE_SUPABASE_ANON_KEY`)

---

## 🎯 Summary

| Key Type | Where to Use | Purpose |
|----------|-------------|---------|
| **Anon Key** | Frontend (`VITE_SUPABASE_ANON_KEY`) | Public access, restricted by RLS |
| **Service Key** | Backend (`SUPABASE_SERVICE_KEY`) | Admin access, bypasses RLS |

---

## Alternative: Disable RLS (Not Recommended)

If you can't get the service key, you can temporarily disable RLS:

1. Go to Supabase Dashboard → **Database** → **Tables**
2. Click `users` table → **RLS is enabled** button
3. Click **Disable RLS** (⚠️ only for development!)

But **getting the service key is the proper solution**!

---

**Ready?** Get your service key and restart the backend! 🚀

