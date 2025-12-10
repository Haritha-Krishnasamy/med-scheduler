import os
import base64
import json
from typing import List
from datetime import date, datetime
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import google.generativeai as genai
from dotenv import load_dotenv

from database import engine, Base, get_db
from models import Dose
from schemas import DoseCreate, DoseResponse, DoseUpdate, ParsedResponse

# --- Configuration ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-pro')

app = FastAPI()

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Lifetime Events ---
@app.on_event("startup")
async def startup():
    # Create DB tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# ===========================
# ROOT ENDPOINT (NEW Added to fix 404)
# ===========================
@app.get("/")
def read_root():
    return {"status": "Med Scheduler Backend is running successfully!"}

# ===========================
# AI ENDPOINT
# ===========================
@app.post("/api/analyze", response_model=ParsedResponse)
async def analyze_medicine_image(file: UploadFile = File(...)):
    if not api_key: raise HTTPException(status_code=503, detail="AI Service missing API Key.")
    
    contents = await file.read()
    base64_image = base64.b64encode(contents).decode("utf-8")
    
    prompt_text = """
    You are a medical assistant. Analyze the image of a medicine list.
    Medicines often have schedules that change over time (e.g., "twice daily for a week, then once daily").
    Your task is to extract the name and break down the schedule into sequential phases.

    For each medicine, output:
    1. name: Medicine name.
    2. general_notes: General instructions.
    3. phases: A list of schedule phases. Each phase must have:
       - "frequency_hours": Integer hours between doses (e.g., 24=daily, 12=bid).
       - "duration_days": Integer days this phase lasts.
       - "phase_notes": Specific notes for this phase (e.g., "week 1 taper").

    IMPORTANT: Return ONLY valid raw JSON adhering exactly to this structure:
    {"medicines": [{"name": "Med A", "general_notes": "...", "phases": [{"frequency_hours": 8, "duration_days": 7, "phase_notes": "..."}, ...]}]}
    Do not include markdown formatting.
    """
    try:
        image_bytes = base64.b64decode(base64_image)
        contents = [prompt_text, {"mime_type": "image/jpeg", "data": image_bytes}]
        response = model.generate_content(contents)
        cleaned_content = response.text.strip().replace("```json", "").replace("```", "")
        json_data = json.loads(cleaned_content)
        return ParsedResponse(**json_data)
    except Exception as e:
        print(f"AI Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ===========================
# DATABASE CRUD ENDPOINTS
# ===========================

# 1. CREATE: Bulk save generated schedule
@app.post("/api/schedule", status_code=201)
async def save_schedule(doses: List[DoseCreate], db: AsyncSession = Depends(get_db)):
    new_doses = [Dose(**dose.dict()) for dose in doses]
    db.add_all(new_doses)
    await db.commit()
    return {"message": f"Saved {len(new_doses)} doses successfully"}

# 2. READ: Get doses for a specific date
@app.get("/api/schedule", response_model=List[DoseResponse])
async def get_schedule(query_date: date, db: AsyncSession = Depends(get_db)):
    start_dt = datetime.combine(query_date, datetime.min.time())
    end_dt = datetime.combine(query_date, datetime.max.time())
    
    result = await db.execute(
        select(Dose)
        .filter(Dose.dose_datetime >= start_dt, Dose.dose_datetime <= end_dt)
        .order_by(Dose.dose_datetime)
    )
    return result.scalars().all()

# 3. UPDATE: Modify a specific dose time
@app.put("/api/schedule/{dose_id}", response_model=DoseResponse)
async def update_dose(dose_id: int, dose_update: DoseUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Dose).filter(Dose.id == dose_id))
    db_dose = result.scalar_one_or_none()
    if db_dose is None: raise HTTPException(status_code=404, detail="Dose not found")

    if dose_update.dose_datetime:
        db_dose.dose_datetime = dose_update.dose_datetime
    
    await db.commit()
    await db.refresh(db_dose)
    return db_dose

# 4. DELETE: Remove a dose
@app.delete("/api/schedule/{dose_id}", status_code=204)
async def delete_dose(dose_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Dose).filter(Dose.id == dose_id))
    db_dose = result.scalar_one_or_none()
    if db_dose is None: raise HTTPException(status_code=404, detail="Dose not found")
    
    await db.delete(db_dose)
    await db.commit()
    return None