# migration_script.py - Run this once to create new tables

from sqlalchemy import create_engine
from models import Base
from database import DATABASE_URL

def run_migration():
    """Create new conversation tables while keeping old chat table"""
    engine = create_engine(DATABASE_URL)
    
    print("Creating new conversation tables...")
    
    # This will create new tables if they don't exist, without dropping existing ones
    Base.metadata.create_all(bind=engine)
    
    print("✅ Migration completed successfully!")
    print("📋 New tables created:")
    print("  - conversations")
    print("  - messages") 
    print("📝 Old 'chats' table preserved for backward compatibility")

if __name__ == "__main__":
    run_migration()