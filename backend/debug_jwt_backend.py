# backend/debug_jwt_backend.py - Debug JWT on backend side
from app import create_app
from flask_jwt_extended import decode_token, get_jwt_identity
import jwt
from models import User

def debug_jwt_backend():
    """Debug JWT configuration on backend"""
    
    app = create_app()
    with app.app_context():
        print("🔍 BACKEND JWT DEBUG")
        print("=" * 50)
        
        # 1. Check JWT configuration
        print("📋 JWT Configuration:")
        print(f"   JWT_SECRET_KEY: {app.config['JWT_SECRET_KEY']}")
        print(f"   JWT_ALGORITHM: {app.config.get('JWT_ALGORITHM', 'HS256')}")
        print(f"   JWT_ACCESS_TOKEN_EXPIRES: {app.config['JWT_ACCESS_TOKEN_EXPIRES']}")
        
        # 2. Test token from the script output
        test_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc1NDkxNzI5OSwianRpIjoiYTE0MTgwZTctYjhjMy00NDRlLTgzNmEtYjA0ZDA3Y2U0ZjljIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6MSwibmJmIjoxNzU0OTE3Mjk5LCJleHAiOjE3NTc1MDkyOTl9.FP5tvJDzubj7LTYQdxO1FXuCY1XkxyzswsWPF-rDVKw"
        
        print(f"\n🧪 Testing Token:")
        print(f"   Token: {test_token[:50]}...")
        
        # 3. Try to decode with PyJWT directly
        try:
            print("\n📝 Decoding with PyJWT...")
            decoded = jwt.decode(
                test_token, 
                app.config['JWT_SECRET_KEY'], 
                algorithms=[app.config.get('JWT_ALGORITHM', 'HS256')]
            )
            print("✅ PyJWT decode successful:")
            print(f"   User ID: {decoded.get('sub')}")
            print(f"   Issued at: {decoded.get('iat')}")
            print(f"   Expires: {decoded.get('exp')}")
            print(f"   Token type: {decoded.get('type')}")
        except jwt.ExpiredSignatureError:
            print("❌ Token expired")
        except jwt.InvalidTokenError as e:
            print(f"❌ Invalid token: {e}")
        except Exception as e:
            print(f"❌ Decode error: {e}")
        
        # 4. Try with Flask-JWT-Extended
        try:
            print("\n📝 Decoding with Flask-JWT-Extended...")
            decoded_jwt = decode_token(test_token)
            print("✅ Flask-JWT-Extended decode successful:")
            print(f"   Decoded: {decoded_jwt}")
        except Exception as e:
            print(f"❌ Flask-JWT-Extended decode error: {e}")
        
        # 5. Check if user exists
        try:
            user = User.query.get(1)  # User ID from token
            if user:
                print(f"\n👤 User Check:")
                print(f"✅ User exists: {user.email}")
                print(f"   Role: {user.role}")
                print(f"   Active: {user.is_active}")
            else:
                print("\n❌ User ID 1 not found in database")
        except Exception as e:
            print(f"\n❌ User query error: {e}")
        
        # 6. Test creating a new token right now
        try:
            print(f"\n🔄 Creating fresh token...")
            from flask_jwt_extended import create_access_token
            user = User.query.get(1)
            if user:
                fresh_token = create_access_token(identity=user.id)
                print(f"✅ Fresh token created: {fresh_token[:50]}...")
                
                # Test this fresh token
                try:
                    decoded_fresh = decode_token(fresh_token)
                    print(f"✅ Fresh token decodes successfully")
                    print(f"   User ID: {decoded_fresh.get('sub')}")
                except Exception as e:
                    print(f"❌ Fresh token decode error: {e}")
        except Exception as e:
            print(f"❌ Fresh token creation error: {e}")
        
        # 7. Check JWT error handlers
        print(f"\n⚙️ JWT Error Handlers:")
        print(f"   Expired token loader: {hasattr(app, '_jwt_manager')}")
        print(f"   Invalid token loader: {hasattr(app, '_jwt_manager')}")
        
        print("\n" + "=" * 50)
        print("🎯 RECOMMENDATIONS:")
        print("1. Check if JWT_SECRET_KEY is consistent")
        print("2. Verify Flask-JWT-Extended is properly configured")
        print("3. Check if JWT error handlers are interfering")

if __name__ == '__main__':
    debug_jwt_backend()