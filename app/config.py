import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://deribit_user:123@localhost:5432/Deribit")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    DERIBIT_API_BASE = "https://www.deribit.com/api/v2"

settings = Settings()