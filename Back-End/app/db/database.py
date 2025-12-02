from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import as_declarative, declared_attr, declarative_base
from sqlalchemy.orm import sessionmaker
# from dotenv import load_dotenv

# Load environment variables
# load_dotenv()
from .db_creds import *

# Database connection settings
DB_USER = USER
DB_PASSWORD = PASSWORD
DB_HOST = HOST
DB_PORT = PORT
DB_NAME = DATABASE

# SQLAlchemy database URL
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
# DATABASE_URL = "postgresql://harry:Harry#44@edtech@127.0.0.1:5432/edtech"
engine = create_engine(DATABASE_URL)

# Create the base class
Base = declarative_base()

# Create a session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Dependency for creating and closing database sessions
def get_db():
    """
    Yields a database session and ensures it is closed after use.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()





