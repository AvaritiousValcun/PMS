import os


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-change-me')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///pms.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-only-change-me-too')
    JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', '3600'))
    # account lock-out: consecutive failures before locking, and for how long
    LOGIN_MAX_FAILED = int(os.getenv('LOGIN_MAX_FAILED', '5'))
    LOGIN_LOCK_MINUTES = int(os.getenv('LOGIN_LOCK_MINUTES', '15'))
    # login throttling: max attempts per client IP inside the window (seconds)
    LOGIN_RATE_MAX = int(os.getenv('LOGIN_RATE_MAX', '10'))
    LOGIN_RATE_WINDOW = int(os.getenv('LOGIN_RATE_WINDOW', '60'))
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')
    # AI is optional: with no key the assistant uses its built-in fallback answers
    AI_PROVIDER = os.getenv('AI_PROVIDER', 'fallback')
    AI_API_KEY = os.getenv('AI_API_KEY', '')
    AI_MODEL = os.getenv('AI_MODEL', 'claude-sonnet-5-5')
    AI_MESSAGES_PER_HOUR = int(os.getenv('AI_MESSAGES_PER_HOUR', '30'))


class TestConfig(Config):
    TESTING = True
    LOGIN_RATE_MAX = 1000          # tests log in constantly; test_security lowers it explicitly
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
