from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func

engine = create_engine("sqlite:///./depozite.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Warehouse(Base):
    __tablename__ = "warehouses"

    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String(100), nullable=False)
    location     = Column(String(200), nullable=False)
    capacity     = Column(Float, nullable=False)
    manager_name = Column(String(100))
    phone        = Column(String(20))
    created_at   = Column(DateTime, server_default=func.now())