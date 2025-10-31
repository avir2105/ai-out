# ⚠️ IMPORTANT: Restart Required

## The Issue

Your browser has **old user data** with an invalid UUID format from before the fixes were applied.

**Current user_id in localStorage:** `U1760969354912` ❌  
**Expected format:** `550e8400-e29b-41d4-a716-446655440000` ✅

## 🔧 How to Fix

### Option 1: Clear Browser Data (Recommended)

1. **Open Browser DevTools:**
   - Press `F12` or `Ctrl+Shift+I`

2. **Go to Console tab**

3. **Run this command:**
   ```javascript
   localStorage.clear()
   ```

4. **Refresh the page:**
   - Press `F5` or `Ctrl+R`

5. **Complete onboarding again** from the start

---

### Option 2: Clear Specific Keys

If you want to keep other data, clear only the user data:

```javascript
localStorage.removeItem('user')
localStorage.removeItem('wardrobe')
localStorage.removeItem('chatHistory')
```

Then refresh and complete onboarding again.

---

## ✅ Verification

After clearing and completing onboarding:

1. **Open DevTools Console**
2. **Check your user data:**
   ```javascript
   JSON.parse(localStorage.getItem('user'))
   ```
3. **Verify userId format:**
   - ❌ Should NOT be: `U1760969354912`
   - ✅ Should be: `550e8400-e29b-41d4-a716-446655440000` (UUID format)

---

## 🚀 What Should Work After

Once you have a valid UUID:

1. ✅ **Upload images** → Gemini AI classifies them
2. ✅ **Store in Supabase** → No UUID errors
3. ✅ **View wardrobe** → Items loaded from backend
4. ✅ **Chat with AI** → Personalized recommendations

---

## 🐛 If Still Having Issues

### Check Gemini Model
The backend now uses `gemini-pro-vision` and `gemini-pro`. 

If you still see Gemini errors, check your API key:
```bash
# In backend/.env
GEMINI_API_KEY=your_actual_key_here
```

Get a key from: https://makersuite.google.com/app/apikey

### Restart Backend
If models still fail, restart the backend:
```bash
cd backend
# Stop with Ctrl+C
python main.py  # Start again
```

---

## Summary

**The root cause:** Old user data with invalid UUID format

**The solution:** Clear localStorage and complete onboarding fresh

**Expected result:** Proper UUID → All backend operations work ✅

---

**Need help?** Check these logs:
- **Frontend:** Browser DevTools Console (F12)
- **Backend:** Terminal where `python main.py` is running

