import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.mfd_dashboard.db.session import SessionLocal
from src.mfd_dashboard.db.models import User, APIKey
from src.mfd_dashboard.password_security import hash_password
from src.mfd_dashboard.auth import APIKey

db = SessionLocal()
try:
    user = db.query(User).filter(User.username == 'admin').first()
    if not user:
        user = User(
            username='admin',
            email='admin@local',
            full_name='Admin User',
            role='admin',
            password_hash='placeholder_hash',
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f'Created user: {user.username}')
    else:
        print(f'User exists: {user.username}')
    
    api_key_obj = db.query(APIKey).filter(APIKey.user_id == user.id, APIKey.name == 'default').first()
    if not api_key_obj:
        raw_key, key_hash, key_prefix = APIKey.generate_key()
        api_key_obj = APIKey(
            user_id=user.id,
            name='default',
            key_hash=key_hash,
            key_prefix=raw_key[:12],
            role='admin',
            is_active=True
        )
        db.add(api_key_obj)
        db.commit()
        db.refresh(api_key_obj)
        print(f'Created API key: {raw_key}')
    else:
        print(f'API key exists: {api_key_obj.key_prefix}...')
finally:
    db.close()