from models import Base
from sqlalchemy import create_engine

# Connecting to SQLite database
engine = create_engine("sqlite:///./dlp.db")

# Create all tables defined in models.py
Base.metadata.create_all(engine)

print("✅ Tables created successfully!")
