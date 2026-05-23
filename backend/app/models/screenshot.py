from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.models import Base


class Screenshot(Base):
    __tablename__ = "screenshots"
    
    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(String, index=True)
    platform = Column(String)
    file_path = Column(String)
    ocr_text = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    analysis_data = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    session_id = Column(String, ForeignKey("sessions.session_id"), nullable=True)
