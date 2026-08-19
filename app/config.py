import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'boaz360-xunei-luxury-ecommerce-secret-key-2025')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f"sqlite:///{BASE_DIR / 'database' / 'xunei_store.db'}"
    MERCADOPAGO_PUBLIC_KEY = os.environ.get('MERCADOPAGO_PUBLIC_KEY', 'TEST-PUBLIC-KEY-BOAZ360')
    MERCADOPAGO_ACCESS_TOKEN = os.environ.get('MERCADOPAGO_ACCESS_TOKEN', 'TEST-ACCESS-TOKEN-BOAZ360')
    WHATSAPP_NUMBER = os.environ.get('WHATSAPP_NUMBER', '5511945956609')
    STORE_NAME = "iPhone Prime - Xunei"
    AGENCY_NAME = "Boaz360 Soluções Tecnológicas"

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    # Para PostgreSQL no PythonAnywhere ou Render/Supabase
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
