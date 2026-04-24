#!/usr/bin/env python3
"""
Database initialization script for HCP CRM.
This script creates all tables in the database.
"""

from app.database import Base, engine
from app.db_models import InteractionSnapshot


def init_database():
    """Initialize the database with all tables."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    print("\nTables created:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")


if __name__ == "__main__":
    init_database()
