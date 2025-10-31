# 🔥 RLS Policy Error - FIXED!

## ✅ What I Fixed

Changed backend to use **service key** instead of anon key:

**File:** `backend/database/supabase_client.py`

```python
# Before (using anon key - restricted by RLS)
self.client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)

# After (using service key - bypasses RLS) ✅
self.client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
```

---

## ⚠️ ACTION REQUIRED

Your `backend/.env` currently has the **anon key** for both values. You need to get the actual **service role key** from Supabase.

### 🚀 Quick Steps:

1. **Go to:** https://supabase.com/dashboard
2. **Select project:** txickomwpuqpwnpidkie
3. **Navigate:** Settings → API
4. **Copy:** `service_role` key (long key, starts with `eyJ...`)
5. **Update** `backend/.env`:
   ```env
   SUPABASE_SERVICE_KEY=<paste_your_actual_service_key_here>
   ```
6. **Restart backend:**
   ```bash
   # Stop with Ctrl+C, then:
   python main.py
   ```

---

## 🎯 Expected Result

After updating the service key:

```
✅ Supabase client initialized with service key
✅ POST /api/auth/create-user - 200 OK
✅ User created successfully!
```

---

## 📚 Detailed Guide

See **`GET_SERVICE_KEY.md`** for step-by-step instructions with screenshots.

---

## Alternative (Quick Test Only)

If you just want to test quickly, you can temporarily disable RLS:

1. Supabase Dashboard → Database → Tables
2. Click `users` table
3. Click "Disable RLS"

⚠️ **But getting the service key is the proper solution!**

---

**Status:** Backend fixed, waiting for service key! 🔑

