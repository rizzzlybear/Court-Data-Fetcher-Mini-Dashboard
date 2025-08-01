from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()

class Query(Base):
    __tablename__ = 'queries'
    
    id = Column(Integer, primary_key=True)
    case_type = Column(String(100), nullable=False)
    case_number = Column(String(50), nullable=False)
    filing_year = Column(String(4), nullable=False)
    search_timestamp = Column(DateTime, default=datetime.utcnow)
    response_data = Column(JSON)
    status = Column(String(20), default='pending')  # pending, success, error
    error_message = Column(Text)

class Case(Base):
    __tablename__ = 'cases'
    
    id = Column(Integer, primary_key=True)
    case_number = Column(String(50), nullable=False)
    case_type = Column(String(100), nullable=False)
    filing_year = Column(String(4), nullable=False)
    petitioner = Column(String(500))
    respondent = Column(String(500))
    filing_date = Column(String(50))
    next_hearing_date = Column(String(50))
    orders = Column(JSON)  # Array of order objects
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

def get_database_url():
    """Get database URL from environment or use default SQLite"""
    return os.getenv('DATABASE_URL', 'sqlite:///court_tracker.db')

def create_engine_and_session():
    """Create database engine and session"""
    database_url = get_database_url()
    engine = create_engine(database_url)
    Session = sessionmaker(bind=engine)
    return engine, Session

def init_database():
    """Initialize database tables"""
    engine, _ = create_engine_and_session()
    Base.metadata.create_all(engine)
    return engine 