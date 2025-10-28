"""Data layer for the api users."""

# from typing import List
from sqlalchemy import create_engine, event, MetaData
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import SQLAlchemyError

Base = declarative_base()


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, _connection_record):
    """Listener to enable foreign keys on sqlite connections."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


class Database:
    """Data layer for the API using SQLAlchemy."""

    def __init__(self, db_url: str = "sqlite:///dbfile"):
        """
        Initializes the database connection.
        Args:
        db_url (str): URL for the SQLite database.
        """
        self.engine = create_engine(db_url)
        self.metadata = MetaData()
        self.session_maker = sessionmaker(bind=self.engine)
        self.session = self.session_maker()

    def create_all_tables(self) -> bool:
        """Create all tables defined in the models."""
        try:
            Base.metadata.create_all(self.engine)
            return True
        except SQLAlchemyError as _:
            return False
