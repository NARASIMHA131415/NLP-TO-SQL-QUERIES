# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'nl2sql-secret-key'
    DATABASE_TYPE = os.environ.get('DB_TYPE') or 'sqlite'
    DATABASE_PATH = os.environ.get('DB_PATH') or 'company.db'

    # MySQL config (if using MySQL)
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or ''
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE') or 'company'

    # NLP Settings
    CONFIDENCE_THRESHOLD = 0.3
    MAX_QUERY_LENGTH = 500
    ENABLE_QUERY_EXECUTION = True

    # Flask Settings
    DEBUG = os.environ.get('DEBUG') or True
    PORT = os.environ.get('PORT') or 5000