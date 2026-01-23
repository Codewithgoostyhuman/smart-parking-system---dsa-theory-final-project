# config.py
"""
Configuration settings for Smart Parking System
"""

import os
from datetime import timedelta


class Config:
    """Base configuration"""
    
    # Application
    APP_NAME = 'Smart Parking System'
    VERSION = '1.0.0'
    
    # Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Data Storage
    DATA_DIRECTORY = os.getenv('DATA_DIRECTORY', 'data')
    AUTO_SAVE_ENABLED = os.getenv('AUTO_SAVE_ENABLED', 'true').lower() == 'true'
    AUTO_SAVE_INTERVAL = int(os.getenv('AUTO_SAVE_INTERVAL', 300))  # 5 minutes
    
    # Parking System
    MAX_ROLLBACK_DEPTH = int(os.getenv('MAX_ROLLBACK_DEPTH', 100))
    BASE_RATE_PER_HOUR = float(os.getenv('BASE_RATE_PER_HOUR', 5.0))
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', '*')
    
    # Rate Limiting
    RATE_LIMIT_ENABLED = os.getenv('RATE_LIMIT_ENABLED', 'true').lower() == 'true'
    RATE_LIMIT_DEFAULT = os.getenv('RATE_LIMIT_DEFAULT', '200 per day, 50 per hour')
    RATE_LIMIT_STORAGE_URL = os.getenv('RATE_LIMIT_STORAGE_URL', 'memory://')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    ENV = 'production'
    
    # Override with stronger security in production
    SECRET_KEY = os.getenv('SECRET_KEY')  # Must be set in production
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')  # Must be set in production
    
    if not SECRET_KEY or not JWT_SECRET_KEY:
        raise ValueError("SECRET_KEY and JWT_SECRET_KEY must be set in production")


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    ENV = 'testing'
    
    # Disable rate limiting in tests
    RATE_LIMIT_ENABLED = False
    
    # Use in-memory storage for tests
    DATA_DIRECTORY = 'test_data'


# Configuration mapping
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(env=None):
    """
    Get configuration based on environment
    
    Args:
        env: Environment name (development, production, testing)
    
    Returns:
        Config class
    """
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    return config_by_name.get(env, DevelopmentConfig)