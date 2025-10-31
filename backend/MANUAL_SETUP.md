# 📋 Manual Supabase Database Setup

## ⚠️ Important: Automated Setup Doesn't Work

The `setup_database.py` script cannot create tables automatically because Supabase doesn't support direct SQL execution via REST API. You **must** use the Supabase Dashboard.

## ✅ Step-by-Step Setup

### 1. Open Supabase SQL Editor

**Direct Link**: https://supabase.com/dashboard/project/txickomwpuqpwnpidkie/sql/new

Or navigate:
- Go to https://supabase.com/dashboard
- Select project: `txickomwpuqpwnpidkie`
- Click **"SQL Editor"** in left sidebar
- Click **"New Query"**

### 2. Copy SQL Schema

Open the file: `backend/database/schema.sql`

**Copy this entire SQL:**

```sql
-- AI Virtual Stylist Database Schema for Supabase
-- Run this in your Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    gender VARCHAR(50) NOT NULL,
    age INTEGER,
    body_type VARCHAR(100),
    skin_tone VARCHAR(100),
    preferred_styles TEXT[],
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Wardrobe Items Table
CREATE TABLE IF NOT EXISTS wardrobe_items (
    item_id VARCHAR(255) PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,
    color VARCHAR(100) NOT NULL,
    style VARCHAR(100),
    fabric VARCHAR(100),
    occasion TEXT[],
    description TEXT,
    image_path TEXT NOT NULL,
    image_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Chat Sessions Table
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    session_name VARCHAR(255) DEFAULT 'New Chat',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Chat Messages Table
CREATE TABLE IF NOT EXISTS chat_messages (
    message_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_wardrobe_user ON wardrobe_items(user_id);
CREATE INDEX IF NOT EXISTS idx_wardrobe_category ON wardrobe_items(category);
CREATE INDEX IF NOT EXISTS idx_wardrobe_color ON wardrobe_items(color);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user ON chat_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_timestamp ON chat_messages(timestamp);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE wardrobe_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_messages ENABLE ROW LEVEL SECURITY;

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Add triggers for updated_at
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_wardrobe_items_updated_at
    BEFORE UPDATE ON wardrobe_items
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_chat_sessions_updated_at
    BEFORE UPDATE ON chat_sessions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

### 3. Run the SQL

- Paste the SQL in Supabase SQL Editor
- Click **"Run"** button (bottom right)
- Or press **Ctrl+Enter** (Windows) / **Cmd+Enter** (Mac)

You should see: ✅ **"Success. No rows returned"**

### 4. Verify Tables Created

Click **"Table Editor"** in the left sidebar.

You should see these tables:

| Table Name | Status |
|------------|--------|
| users | ✅ Created |
| wardrobe_items | ✅ Created |
| chat_sessions | ✅ Created |
| chat_messages | ✅ Created |

### 5. Test Connection

```bash
cd backend
python test_connection.py
```

You should now see:
```
✅ Supabase: OK
```

## 🎉 Done!

Your database is now ready. Next steps:

```bash
# Start backend
cd backend
python main.py

# Start frontend (new terminal)
npm run dev
```

## 🐛 Troubleshooting

### "Table already exists" error
- This is fine! It means tables are created
- Just click "Run" anyway to create any missing tables

### Still can't connect
1. Check `.env` file has correct credentials
2. Verify you're in the correct Supabase project
3. Check Table Editor to confirm tables exist

### RLS Policies Issue
If you get permission errors later, you may need to disable RLS for testing:

```sql
ALTER TABLE users DISABLE ROW LEVEL SECURITY;
ALTER TABLE wardrobe_items DISABLE ROW LEVEL SECURITY;
ALTER TABLE chat_sessions DISABLE ROW LEVEL SECURITY;
ALTER TABLE chat_messages DISABLE ROW LEVEL SECURITY;
```

---

**Note**: Manual setup is the only way to create Supabase tables. The automated script cannot work due to API limitations.

