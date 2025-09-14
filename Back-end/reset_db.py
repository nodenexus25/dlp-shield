import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import Base
from sqlalchemy import create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./dlp.db")

engine = create_engine(DATABASE_URL)

if __name__ == "__main__":
    print("⚠️  Dropping all tables...")
    Base.metadata.drop_all(bind=engine)
    print("✅ All tables dropped.")

    print("🔁 Recreating all tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created fresh.")
