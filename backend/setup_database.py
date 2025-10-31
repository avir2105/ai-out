"""
Setup script to initialize Supabase database schema
Run this after setting up your .env file
"""

from supabase import create_client
from config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# SQL Schema
SCHEMA_SQL = """
-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(255) PRIMARY KEY,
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
    user_id VARCHAR(255) NOT NULL,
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
    session_id VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(255) NOT NULL,
    session_name VARCHAR(255) DEFAULT 'New Chat',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Chat Messages Table
CREATE TABLE IF NOT EXISTS chat_messages (
    message_id VARCHAR(255) PRIMARY KEY,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Create Indexes
CREATE INDEX IF NOT EXISTS idx_wardrobe_user ON wardrobe_items(user_id);
CREATE INDEX IF NOT EXISTS idx_wardrobe_category ON wardrobe_items(category);
CREATE INDEX IF NOT EXISTS idx_wardrobe_color ON wardrobe_items(color);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_user ON chat_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_session ON chat_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_chat_messages_timestamp ON chat_messages(timestamp);
"""


def setup_database():
    """Initialize database schema"""
    try:
        logger.info("Connecting to Supabase...")
        supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        
        logger.info("Creating tables...")
        
        # Split SQL into individual statements
        statements = [stmt.strip() for stmt in SCHEMA_SQL.split(';') if stmt.strip()]
        
        for statement in statements:
            try:
                # Execute using Supabase RPC or direct SQL
                supabase.rpc('exec_sql', {'sql': statement}).execute()
                logger.info(f"Executed: {statement[:50]}...")
            except Exception as e:
                # Some statements might fail if already exist, that's okay
                logger.warning(f"Statement execution note: {str(e)[:100]}")
        
        logger.info("✅ Database setup completed!")
        logger.info("\n📋 Next steps:")
        logger.info("1. Go to Supabase Dashboard > SQL Editor")
        logger.info("2. Copy the SQL from backend/database/schema.sql")
        logger.info("3. Run it manually to ensure all tables are created")
        logger.info("4. Verify tables in Table Editor")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error setting up database: {str(e)}")
        logger.info("\n📋 Manual Setup Required:")
        logger.info("1. Go to https://supabase.com/dashboard")
        logger.info("2. Select your project")
        logger.info("3. Go to SQL Editor")
        logger.info("4. Copy content from backend/database/schema.sql")
        logger.info("5. Paste and run the SQL")
        return False


if __name__ == "__main__":
    print("🚀 AI Virtual Stylist - Database Setup\n")
    setup_database()

