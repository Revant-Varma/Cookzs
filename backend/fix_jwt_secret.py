# backend/fix_jwt_subject.py - Fix JWT subject string issue
from app import create_app
from models import db, User
from flask_jwt_extended import create_access_token, create_refresh_token
import json

def fix_jwt_subject():
    """Fix JWT subject issue by passing user ID as string"""
    
    app = create_app()
    with app.app_context():
        print("🔧 Fixing JWT Subject Issue...")
        
        # Find admin user
        admin_user = User.query.filter_by(email='admin@catering.com').first()
        if not admin_user:
            print("❌ Admin user not found!")
            return
        
        print(f"✅ Admin user found: {admin_user.email}")
        print(f"✅ Admin ID: {admin_user.id} (type: {type(admin_user.id)})")
        
        # Generate tokens with user ID as STRING
        print("\n🔄 Generating tokens with string user ID...")
        access_token = create_access_token(identity=str(admin_user.id))  # Convert to string
        refresh_token = create_refresh_token(identity=str(admin_user.id))  # Convert to string
        
        print(f"✅ New Access Token: {access_token[:50]}...")
        print(f"✅ New Refresh Token: {refresh_token[:50]}...")
        
        # Test decoding the new token
        try:
            from flask_jwt_extended import decode_token
            decoded = decode_token(access_token)
            print(f"✅ Token decodes successfully!")
            print(f"   Subject: {decoded.get('sub')} (type: {type(decoded.get('sub'))})")
        except Exception as e:
            print(f"❌ Token decode still fails: {e}")
            return
        
        # Create auth storage with string user ID
        auth_storage = {
            "state": {
                "user": {
                    "id": admin_user.id,
                    "email": admin_user.email,
                    "first_name": admin_user.first_name,
                    "last_name": admin_user.last_name,
                    "role": "admin",  # Use string instead of enum
                    "phone": admin_user.phone,
                    "is_active": admin_user.is_active
                },
                "token": access_token,
                "refreshToken": refresh_token,
                "isAuthenticated": True
            },
            "version": 0
        }
        
        # Save to file
        with open('fixed_auth_storage.json', 'w') as f:
            json.dump(auth_storage, f, indent=2, default=str)
        
        print("\n📋 Fixed authentication data saved to 'fixed_auth_storage.json'")
        
        # Print localStorage command
        auth_string = json.dumps(auth_storage, default=str).replace("'", "\\'")
        print("\n📄 Copy this to localStorage:")
        print(f"localStorage.setItem('auth-storage', '{auth_string}');")
        
        print("\n✅ JWT subject fix complete!")
        print("💡 The issue was that Flask-JWT-Extended requires string subjects, not integers")

if __name__ == '__main__':
    fix_jwt_subject()