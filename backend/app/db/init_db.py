"""
database initialization
creates tables and enables postgis extension
"""
from sqlalchemy import text
from app.db.session import engine
from app.db.models import Base


def init_database():
    """
    initialize database:
    - enable postgis extension
    - create all tables
    """
    with engine.begin() as conn:
        # enable postgis extension
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        
    # create all tables
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully")


if __name__ == "__main__":
    init_database()


