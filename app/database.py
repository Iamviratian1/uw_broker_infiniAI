from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Database configuration - supports both SQLite (local) and PostgreSQL (Supabase)
# Set USE_SUPABASE=true in .env to use Supabase, otherwise uses SQLite
USE_SUPABASE = os.getenv("USE_SUPABASE", "false").lower() == "true"

if USE_SUPABASE:
    # Supabase PostgreSQL configuration
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    SUPABASE_DB_URL = os.getenv("SUPABASE_DB_URL")
    
    if not SUPABASE_DB_URL:
        raise ValueError("SUPABASE_DB_URL environment variable is required when USE_SUPABASE=true")
    
    DATABASE_URL = SUPABASE_DB_URL
    # Add connection pooling and retry settings for Supabase
    engine = create_engine(
        DATABASE_URL,
        pool_size=5,  # Number of connections to maintain
        max_overflow=10,  # Additional connections that can be created
        pool_pre_ping=True,  # Verify connections before use
        pool_recycle=300,  # Recycle connections every 5 minutes
        connect_args={
            "connect_timeout": 10,  # Connection timeout
            "application_name": "uw_broker"  # Application name for monitoring
        }
    )
else:
    # Local SQLite configuration
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./loan_underwriting.db")
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close() 