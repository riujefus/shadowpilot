from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.models import Base


class Log(Base):
    __tablename__ = "logs"
    
    id = Column(Integer, primary_key=True, index=True)
    level = Column(String)  # INFO, WARNING, ERROR, DEBUG
    worker_id = Column(String, nullable=True)
    message = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
