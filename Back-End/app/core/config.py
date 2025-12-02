import os
from dotenv import load_dotenv

# Load environment variables from a .env file
load_dotenv()

class Settings:
    # General settings
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "MyFastAPIProject")
    PROJECT_VERSION: str = os.getenv("PROJECT_VERSION", "1.0.0")
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key")  # Replace with a strong key
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_DAYS: int = 7 # int(os.getenv("ACCESS_TOKEN_EXPIRE_DAYS"))  # in days
    
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/dbname")
    
    # Additional configurations can be added as necessary
    FROM_EMAIL: str = os.getenv("FROM_EMAIL", "sainiharender44@gmail.com")
    FROM_EMAIL_PASSWORD: str = os.getenv("FROM_EMAIL_PASSWORD", "HArrY%2344%40gmail")

# Instantiate settings
settings = Settings()
