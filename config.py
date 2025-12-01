import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import AnyHttpUrl, PostgresDsn

load_dotenv(os.getenv("ENV_FILE", ".env"))

class Config:

    ACCESS_TOKEN_EXPIRE_MINUTES = 60
    JWT_SECRET_KEY = "b7c4f1e2a9d84c6f93f0a5b2c7e1d9f6c4a7b2e9d1f3a6c8e4b9f2d7c1a5e8f"
    REFRESH_TOKEN_EXPIRE_DAYS = 7  
    JWT_ALGORITHM = "HS256"
    
    @staticmethod
    def assemble_db_connection():
        return PostgresDsn.build(
            scheme="postgresql",
            username=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            port=int(os.environ["POSTGRES_PORT"]),
            host=os.environ["POSTGRES_SERVER"],
            path=os.environ["POSTGRES_DB"] or "",
        ).unicode_string()