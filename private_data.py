import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('FLASK_SECRET_KEY')
if not SECRET_KEY or len(SECRET_KEY) < 32:
    raise ValueError("FLASK_SECRET_KEY в .env должен быть длиной минимум 32 символа")

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/portfolio_app')
PERMANENT_SESSION_LIFETIME = timedelta(minutes=3)