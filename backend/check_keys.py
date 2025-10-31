"""
Quick script to verify your Supabase keys are different
"""
import os
from dotenv import load_dotenv

load_dotenv()

anon_key = os.getenv('SUPABASE_KEY', '')
service_key = os.getenv('SUPABASE_SERVICE_KEY', '')

print("=" * 60)
print("SUPABASE KEYS CHECK")
print("=" * 60)

print(f"\n1. SUPABASE_KEY (anon):")
print(f"   First 50 chars: {anon_key[:50]}...")
print(f"   Length: {len(anon_key)} characters")

print(f"\n2. SUPABASE_SERVICE_KEY:")
print(f"   First 50 chars: {service_key[:50]}...")
print(f"   Length: {len(service_key)} characters")

print("\n" + "=" * 60)
if anon_key == service_key:
    print("❌ ERROR: Both keys are IDENTICAL!")
    print("❌ You need to replace SUPABASE_SERVICE_KEY with the actual service_role key!")
    print("\n📋 How to fix:")
    print("1. Go to: https://supabase.com/dashboard")
    print("2. Select project → Settings → API")
    print("3. Copy the 'service_role' key (it's longer)")
    print("4. Paste in backend/.env for SUPABASE_SERVICE_KEY")
    print("5. Restart backend: python main.py")
else:
    print("✅ Keys are DIFFERENT - this is correct!")
    print("✅ Service key is properly configured")
    
print("=" * 60)

