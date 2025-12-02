import os
import base64
import json
from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

# --- Configuration ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("Error: GOOGLE_API_KEY not found in .env file.")
    exit(1)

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

# --- New Data Models for Varying Schedules ---

# A single phase of a schedule (e.g., "for the first week")
class SchedulePhase(BaseModel):
    # E.g., 12 for "twice daily", 24 for "daily", 168 for "weekly"
    frequency_hours: Optional[int] = None
    # Duration of this specific phase
    duration_days: Optional[int] = 7
    # Notes specific to this phase (e.g., "starting dose")
    phase_notes: Optional[str] = None

# The parent medicine object holding a list of phases
class MedicineInfo(BaseModel):
    name: str
    general_notes: Optional[str] = None
    # A list of sequential schedule phases
    phases: List[SchedulePhase]

class ParsedResponse(BaseModel):
    medicines: List[MedicineInfo]

# --- Core AI Logic ---
def analyze_image_with_ai(base64_image: str) -> ParsedResponse:
    prompt_text = """
    You are a medical assistant. Analyze the image of a medicine list.
    Medicines often have schedules that change over time (e.g., "twice daily for a week, then once daily for another week").
    Your task is to extract the name and break down the schedule into sequential phases.

    For each medicine, output:
    1. name: Medicine name.
    2. general_notes: General instructions.
    3. phases: A list of schedule phases. Each phase must have:
       - "frequency_hours": Integer hours between doses (e.g., 24=daily, 12=bid).
       - "duration_days": Integer days this phase lasts.
       - "phase_notes": Specific notes for this phase (e.g., "week 1 taper").

    Example output structure for varying schedule:
    {"medicines": [
      {
        "name": "Prednisone",
        "general_notes": "Take with food",
        "phases": [
          {"frequency_hours": 12, "duration_days": 5, "phase_notes": "5 days starting dose"},
          {"frequency_hours": 24, "duration_days": 5, "phase_notes": "5 days tapering dose"}
        ]
      }
    ]}

    IMPORTANT: Return ONLY valid raw JSON adhering exactly to this structure. No markdown formatting.
    """

    try:
        image_bytes = base64.b64decode(base64_image)
        contents = [prompt_text, {"mime_type": "image/jpeg", "data": image_bytes}]
        response = model.generate_content(contents)
        cleaned_content = response.text.strip().replace("```json", "").replace("```", "")
        json_data = json.loads(cleaned_content)
        return ParsedResponse(**json_data)

    except json.JSONDecodeError:
        print(f"AI JSON Parse Error.\nRaw output: {response.text}")
        raise HTTPException(status_code=500, detail="AI response was not valid JSON.")
    except Exception as e:
        print(f"AI Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze", response_model=ParsedResponse)
async def analyze_medicine_image(file: UploadFile = File(...)):
    contents = await file.read()
    base64_image = base64.b64encode(contents).decode("utf-8")
    try:
        return analyze_image_with_ai(base64_image)
    except HTTPException as he: raise he
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))