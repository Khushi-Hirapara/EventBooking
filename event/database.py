from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from config import Config


engine = create_engine(
    Config.assemble_db_connection(),
)
SessionLocal = sessionmaker(bind=engine,autocommit=False,autoflush=False,)
Base = declarative_base()


def get_db():
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()









