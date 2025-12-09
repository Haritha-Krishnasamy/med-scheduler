from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# --- AI ANALYSIS SCHEMAS ---
class SchedulePhase(BaseModel):
    frequency_hours: Optional[int] = None
    duration_days: Optional[int] = 7
    phase_notes: Optional[str] = None

class MedicineInfo(BaseModel):
    name: str
    general_notes: Optional[str] = None
    phases: List[SchedulePhase]

class ParsedResponse(BaseModel):
    medicines: List[MedicineInfo]

# --- DATABASE CRUD SCHEMAS ---
class DoseCreate(BaseModel):
    med_name: str
    dose_datetime: datetime
    notes: Optional[str] = None
    taken: bool = False

class DoseUpdate(BaseModel):
    dose_datetime: Optional[datetime] = None # Only allowing time updates for now
    taken: Optional[bool] = None

class DoseResponse(DoseCreate):
    id: int
    class Config:
        from_attributes = True