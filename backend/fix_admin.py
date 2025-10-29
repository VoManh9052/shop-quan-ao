import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pathlib import Path
from passlib.context import CryptContext

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

async def fix_admin():
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    
    pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
    
    # Delete existing admin
    await db.users.delete_many({'email': 'admin'})
    
    # Create new admin with proper hash
    admin_user = {
        'id': 'admin-user-id',
        'email': 'admin',
        'full_name': 'Administrator',
        'phone': None,
        'address': None,
        'role': 'admin',
        'is_active': True,
        'created_at': '2024-01-01T00:00:00',
        'password': pwd_context.hash('123')
    }
    
    await db.users.insert_one(admin_user)
    print('✅ Admin user recreated successfully')
    
    # Verify admin exists
    admin = await db.users.find_one({'email': 'admin'})
    if admin:
        print('✅ Admin user verified in database')
        print(f'Role: {admin["role"]}')
        print(f'Active: {admin["is_active"]}')
    else:
        print('❌ Admin user not found')
    
    client.close()

if __name__ == "__main__":
    asyncio.run(fix_admin())
