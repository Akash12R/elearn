import os
from datetime import timedelta

class Config:
    """Application configuration"""
    
    # Basic Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'beyondchats-learning-hub-secret-key-2024'
    
    # Database configuration
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'elearn.db'
    
    # File upload configuration
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads/pdfs'
    ALLOWED_EXTENSIONS = {'pdf'}
    
    # API configuration
    API_VERSION = '1.0.0'
    API_TITLE = 'BeyondChats Learning Hub API'
    
    # CORS configuration
    CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:8080', 'http://127.0.0.1:3000']
    
    # Logging configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
    LOG_FILE = os.environ.get('LOG_FILE') or 'app.log'
    
    # AI Service configuration
    AI_SERVICE_TIMEOUT = 30  # seconds
    MAX_QUIZ_QUESTIONS = 50
    DEFAULT_QUIZ_QUESTIONS = 10
    
    # Rate limiting (requests per minute)
    RATE_LIMIT_UPLOADS = 10
    RATE_LIMIT_CHAT = 30
    RATE_LIMIT_QUIZ = 5

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Override with more secure settings for production
    MAX_CONTENT_LENGTH = 25 * 1024 * 1024  # 25MB for production
    
class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = ':memory:'  # In-memory database for tests

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}