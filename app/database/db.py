from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine

from dotenv import load_dotenv
import os
load_dotenv()
SUPABASE_KEY=os.getenv("SUPABASE_URL")

if not SUPABASE_KEY:
    raise ValueError("Unable to find SUPABASE URL. Please add the proper key.")

engine = create_engine(SUPABASE_KEY)
LocalSession = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    with LocalSession() as session:
        yield session