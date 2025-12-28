# backend/config.py - FIXED VERSION
import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production-12345'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///catering.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration - FIXED
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-change-in-production-67890'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(days=30)  # 30 days
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)  # 30 days
    
    # JWT Algorithm (explicit)
    JWT_ALGORITHM = 'HS256'
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    # Mail settings (for future use)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')

class DevelopmentConfig(Config):
    DEBUG = True
    # Use longer secrets for development
    SECRET_KEY = 'development-secret-key-very-long-and-secure-12345678901234567890'
    JWT_SECRET_KEY = 'jwt-development-secret-key-very-long-and-secure-98765432109876543210'

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}