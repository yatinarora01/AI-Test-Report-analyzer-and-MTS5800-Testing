from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime

Base = declarative_base()

class TestReport(Base):
    __tablename__ = "test_reports"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    test_type = Column(String)
    fault_type = Column(String)
    status = Column(String)
    recommendation = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
