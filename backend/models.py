from sqlalchemy import Column, Integer, String, DateTime, Boolean
from database import Base

class Dose(Base):
    __tablename__ = "doses"

    id = Column(Integer, primary_key=True, index=True)
    med_name = Column(String, index=True)
    # Stores YYYY-MM-DD HH:MM:SS
    dose_datetime = Column(DateTime(timezone=True), index=True)
    notes = Column(String, nullable=True)
    taken = Column(Boolean, default=False)