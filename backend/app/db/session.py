from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings  # ✅ fixed import path

# Create base class for models
Base = declarative_base()

# SQLAlchemy engine using your configured DB URL
engine = create_engine(settings.DATABASE_URL)

# SessionLocal will be used to get DB sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
