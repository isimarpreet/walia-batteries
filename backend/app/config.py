import os
from dotenv import load_dotenv

load_dotenv()

# CORS origins: comma-separated list in ALLOWED_ORIGINS, defaults to "*"
origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()] or ["*"]

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Database configuration
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_PORT = os.getenv("DB_PORT")

# Seconds a verified access token is trusted before re-checking with Supabase
AUTH_CACHE_TTL = int(os.getenv("AUTH_CACHE_TTL", "60"))
