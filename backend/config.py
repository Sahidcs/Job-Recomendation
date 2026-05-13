import os
from datetime import timedelta


class Config:
    """Base configuration"""

    SQLALCHEMY_DATABASE_URI = 'sqlite:///job_recommendation.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'

    JSON_SORT_KEYS = False

    UPLOAD_FOLDER = os.path.join(
        os.path.dirname(__file__),
        'uploads',
        'resumes'
    )

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # RapidAPI Key
    RAPIDAPI_KEY = "fa98aa874msh589499f0f339e8ap19728cjsn8c26ac0d955b"


class DevelopmentConfig(Config):
    """Development configuration"""

    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration"""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


class ProductionConfig(Config):
    """Production configuration"""

    DEBUG = False
    TESTING = False


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}