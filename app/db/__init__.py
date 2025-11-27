"""Database layer module."""
from app.db.weaviate import WeaviateDatabase

# Singleton database instance
db_instance = None


def get_db() -> WeaviateDatabase:
    """Get or create the database instance."""
    global db_instance
    if db_instance is None:
        db_instance = WeaviateDatabase()
    return db_instance


def set_db(database: WeaviateDatabase) -> None:
    """Set the database instance (useful for testing)."""
    global db_instance
    db_instance = database

