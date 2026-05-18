import os
import urllib.parse
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')

    db_user = os.environ.get('DB_USER', 'root')
    db_pass = urllib.parse.quote_plus(os.environ.get('DB_PASS', ''))
    db_host = os.environ.get('DB_HOST', 'db')
    db_name = os.environ.get('DB_NAME', 'ecommerce_db')

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{db_user}:{db_pass}@{db_host}/{db_name}"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True

    UPLOAD_FOLDER = os.path.join(
        basedir,
        'app',
        'static',
        'uploads'
    )

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}