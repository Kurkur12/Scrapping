from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import QueuePool
from config import DATABASE_URL, DEBUG

# Create engine dengan connection pooling
engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=5,
    max_overflow=10,
    pool_recycle=3600,
    echo=DEBUG,  # Print SQL queries jika DEBUG=True
)

# Session factory
SessionLocal = scoped_session(sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
))

def get_db():
    """Dependency untuk FastAPI atau digunakan langsung"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Buat semua tables dari models"""
    from models.base import Base
    Base.metadata.create_all(bind=engine)

def drop_db():
    """Drop semua tables (gunakan dengan hati-hati!)"""
    from models.base import Base
    Base.metadata.drop_all(bind=engine)
