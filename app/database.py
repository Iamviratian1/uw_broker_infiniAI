"""
Database configuration for the AI-Powered Loan Underwriting System
SQLAlchemy database setup with support for both SQLite and PostgreSQL
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from app.config import DATABASE_URL

# Load environment variables
load_dotenv()

# Database configuration - supports both SQLite (local) and PostgreSQL (Supabase)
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
    engine = create_engine(
        DATABASE_URL, 
        connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
    )

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()


def get_db():
    """
    Dependency to get database session
    
    Yields:
        Session: SQLAlchemy database session
        
    Note:
        Automatically handles session cleanup and rollback on errors
    """
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close() 