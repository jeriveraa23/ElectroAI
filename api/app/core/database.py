from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

class Database:
    """Gestioan conexiones y sesiones con PostgreSQL"""

    def __init__(self, url:str):
        self.engine = create_engine(url)
        self.SessionLocal = sessionmaker(
            autocommit = False,
            autoflush = False,
            bind = self.engine
        )

    def get_session(self) -> Session:
        return self.SessionLocal()