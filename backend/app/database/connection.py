from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app.config import DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT

# URL.create escapes special characters in the password (an f-string does not)
DB_URL = URL.create(
    "postgresql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=int(DB_PORT) if DB_PORT else None,
    database=DB_NAME,
)

engine = create_engine(
    DB_URL,
    pool_pre_ping=True,   # drop connections the Supabase pooler has closed
    pool_recycle=300,     # recycle before idle timeouts kick in
    pool_size=5,
    max_overflow=10,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
