"""
Test script to verify all connections
Run this to check if everything is configured correctly
"""

import sys
import logging
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_supabase():
    """Test Supabase connection"""
    try:
        from supabase import create_client
        logger.info("Testing Supabase connection...")
        
        client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
        
        # Try to list tables
        result = client.table('users').select('user_id').limit(1).execute()
        
        logger.info("✅ Supabase connection successful!")
        return True
    except Exception as e:
        logger.error(f"❌ Supabase connection failed: {str(e)}")
        logger.info("Make sure you've run the schema.sql in Supabase SQL Editor")
        return False


def test_gemini():
    """Test Gemini API"""
    try:
        import google.generativeai as genai
        logger.info("Testing Gemini API...")
        
        if settings.GEMINI_API_KEY == "your_gemini_api_key_here":
            logger.warning("⚠️  Gemini API key not configured")
            logger.info("Get your API key from: https://makersuite.google.com/app/apikey")
            return False
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        
        response = model.generate_content("Hello")
        
        logger.info("✅ Gemini API connection successful!")
        return True
    except Exception as e:
        logger.error(f"❌ Gemini API failed: {str(e)}")
        return False


def test_qdrant():
    """Test Qdrant connection"""
    try:
        from qdrant_client import QdrantClient
        logger.info("Testing Qdrant connection...")
        
        client = QdrantClient(
            url=settings.QDRANT_URL,
            api_key=settings.QDRANT_API_KEY if settings.QDRANT_API_KEY else None
        )
        
        # Try to get collections
        collections = client.get_collections()
        
        logger.info("✅ Qdrant connection successful!")
        logger.info(f"   Collections: {len(collections.collections)}")
        return True
    except Exception as e:
        logger.error(f"❌ Qdrant connection failed: {str(e)}")
        logger.info("Make sure Qdrant is running: docker run -p 6333:6333 qdrant/qdrant")
        return False


def main():
    print("🔍 AI Virtual Stylist - Connection Test\n")
    print("=" * 50)
    
    results = {
        "Supabase": test_supabase(),
        "Gemini API": test_gemini(),
        "Qdrant": test_qdrant()
    }
    
    print("\n" + "=" * 50)
    print("\n📊 Test Results Summary:\n")
    
    for service, status in results.items():
        status_icon = "✅" if status else "❌"
        print(f"{status_icon} {service}: {'OK' if status else 'FAILED'}")
    
    print("\n" + "=" * 50)
    
    if all(results.values()):
        print("\n🎉 All services connected successfully!")
        print("You can now run: python main.py")
    else:
        print("\n⚠️  Some services need configuration:")
        if not results["Supabase"]:
            print("   - Run SQL schema in Supabase Dashboard")
        if not results["Gemini API"]:
            print("   - Add GEMINI_API_KEY to .env file")
        if not results["Qdrant"]:
            print("   - Start Qdrant: docker run -p 6333:6333 qdrant/qdrant")
    
    return all(results.values())


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

