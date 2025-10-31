# 🚨 URGENT: Service Key Required

## ✅ Verification Complete

I just ran a check and confirmed:

```
❌ ERROR: Both keys are IDENTICAL!
❌ SUPABASE_KEY = SUPABASE_SERVICE_KEY (both 208 characters)
```

**You need to get the REAL service_role key from Supabase.**

---

## 🔑 How to Get Service Key (2 Minutes)

### Step 1: Open Supabase Dashboard

**Direct link to your project:**
https://supabase.com/dashboard/project/txickomwpuqpwnpidkie/settings/api

### Step 2: Find the Service Role Key

On the API settings page, you'll see a section called **Project API keys**.

You'll see two keys:

1. **anon / public** 
   - Label: `anon public`
   - Value: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` (208 chars)
   - ✅ This is already correct in your `.env`

2. **service_role** 
   - Label: `service_role` with a 🔒 icon
   - Value: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...` (MUCH LONGER - usually 300+ chars)
   - ❌ This is what you need to copy!

### Step 3: Copy the Service Role Key

**⚠️ Click the "Reveal" button to show the service_role key**

Then click the copy icon 📋 to copy it.

### Step 4: Update Your `.env` File

Open `backend/.env` and replace line 8:

```env
# Before (WRONG - same as anon key)
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR4aWNrb213cHVxcHducGlka2llIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjA5NDk1MjIsImV4cCI6MjA3NjUyNTUyMn0.g9nMIQgL6K3GOoiyKm-O2iwdvGNIipKr4AxlNmDQcg0

# After (CORRECT - service_role key you just copied)
SUPABASE_SERVICE_KEY=<paste_the_service_role_key_here>
```

**The service_role key should be LONGER than 208 characters!**

### Step 5: Verify the Change

Run this command to verify:

```bash
cd backend
python check_keys.py
```

You should see:
```
✅ Keys are DIFFERENT - this is correct!
✅ Service key is properly configured
```

### Step 6: Restart Backend

```bash
# Stop backend with Ctrl+C if running
python main.py
```

---

## ✅ Expected Result

After updating the service key, when you try onboarding again:

```
✅ Supabase client initialized with service key
✅ POST /api/auth/create-user - 200 OK
✅ User created successfully!
```

No more RLS errors! 🎉

---

## 🔍 Visual Guide

### What You'll See in Supabase:

```
Project API keys

┌─────────────────────────────────────────────┐
│ anon                                        │
│ public                                      │
│ eyJhbGci... (208 chars)           [Copy]   │ ← Already in your .env ✅
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ service_role 🔒                             │
│ [Reveal] ← Click this first!                │
│ eyJhbGci... (300+ chars)          [Copy]   │ ← You need THIS one! ❌
└─────────────────────────────────────────────┘
```

---

## 🚨 Important Notes

- **The service_role key is SECRET** - never share it or commit to git
- **Only use it in backend** - never in frontend
- **It bypasses ALL security** - handle with care
- **It's much longer** than the anon key

---

## Alternative (Quick Test Only)

If you can't find the service key right now, you can temporarily disable RLS to test:

1. Go to: https://supabase.com/dashboard/project/txickomwpuqpwnpidkie/database/tables
2. Click the `users` table
3. Toggle "Enable RLS" to OFF

⚠️ **But this is NOT secure for production!** Get the service key ASAP.

---

**Status:** Waiting for you to add the service_role key! 🔑

