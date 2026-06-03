from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import json

from database import SessionLocal, Patient, init_db
from models import PatientCreate, PatientUpdate, PatientResponse

# Create the FastAPI app - THIS WAS MISSING!
app = FastAPI(title="Patient Registration API")

# CORS for any frontend/dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def startup():
    init_db()

# ============ Vapi Webhook Endpoint ============
@app.post("/webhook/vapi")
async def vapi_webhook(payload: dict, db: Session = Depends(get_db)):
    """
    Endpoint that Vapi calls when the agent needs to save a patient.
    Must return Vapi's expected format with results array.
    """
    try:
        # Extract tool call ID and parameters from Vapi's request
        tool_call_id = None
        patient_data = {}
        
        # Vapi sends tool calls in the message.toolCalls array
        if "message" in payload and "toolCalls" in payload["message"]:
            for tool_call in payload["message"]["toolCalls"]:
                if tool_call.get("function", {}).get("name") == "register_patient":
                    tool_call_id = tool_call.get("id")
                    # Get the arguments (could be string or dict)
                    args = tool_call.get("function", {}).get("arguments", {})
                    if isinstance(args, str):
                        args = json.loads(args)
                    patient_data = args
                    break
        
        # If no tool call found, try direct POST (for testing)
        if not patient_data and "first_name" in payload:
            patient_data = payload
            tool_call_id = payload.get("toolCallId", "call_default")
        
        # Validate required fields
        required_fields = ["first_name", "date_of_birth", "sex", "phone_number", 
                          "address_line_1", "city", "state", "zip_code"]
        missing_fields = [f for f in required_fields if f not in patient_data or not patient_data[f]]
        
        if missing_fields:
            return {
                "results": [{
                    "toolCallId": tool_call_id or "call_unknown",
                    "error": f"Missing required fields: {', '.join(missing_fields)}"
                }]
            }
        
        # Clean phone number (remove non-digits)
        phone = patient_data.get("phone_number", "")
        phone = ''.join(filter(str.isdigit, phone))[:10]
        patient_data["phone_number"] = phone
        
        # Check if patient already exists by phone number
        existing = db.query(Patient).filter(
            Patient.phone_number == phone,
            Patient.deleted_at.is_(None)
        ).first()
        
        if existing:
            # Update existing patient
            for key, value in patient_data.items():
                if hasattr(existing, key) and value is not None:
                    setattr(existing, key, value)
            existing.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(existing)
            
            # Return Vapi's expected format
            return {
                "results": [{
                    "toolCallId": tool_call_id,
                    "result": f"Patient {existing.first_name}'s information has been updated successfully."
                }]
            }
        else:
            # Create new patient
            new_patient = Patient(**patient_data)
            db.add(new_patient)
            db.commit()
            db.refresh(new_patient)
            
            # Return Vapi's expected format
            return {
                "results": [{
                    "toolCallId": tool_call_id,
                    "result": f"Patient {new_patient.first_name} has been registered successfully. Their patient ID is {new_patient.id}."
                }]
            }
            
    except Exception as e:
        db.rollback()
        return {
            "results": [{
                "toolCallId": tool_call_id if 'tool_call_id' in locals() else "call_unknown",
                "error": f"Failed to save patient: {str(e)}"
            }]
        }

# ============ REST API Endpoints ============

@app.get("/patients", response_model=List[PatientResponse])
def list_patients(
    last_name: Optional[str] = Query(None),
    date_of_birth: Optional[str] = Query(None),
    phone_number: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Patient).filter(Patient.deleted_at.is_(None))
    
    if last_name:
        query = query.filter(Patient.last_name.ilike(f"%{last_name}%"))
    if date_of_birth:
        query = query.filter(Patient.date_of_birth == date_of_birth)
    if phone_number:
        # Strip non-digits for matching
        cleaned = ''.join(filter(str.isdigit, phone_number))
        query = query.filter(Patient.phone_number == cleaned)
    
    return query.all()

@app.get("/patients/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.deleted_at.is_(None)
    ).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@app.post("/patients", response_model=PatientResponse, status_code=201)
def create_patient(patient: PatientCreate, db: Session = Depends(get_db)):
    # Check for duplicate phone
    existing = db.query(Patient).filter(
        Patient.phone_number == patient.phone_number,
        Patient.deleted_at.is_(None)
    ).first()
    if existing:
        raise HTTPException(status_code=422, detail=f"Patient with phone {patient.phone_number} already exists")
    
    new_patient = Patient(**patient.model_dump())
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient

@app.put("/patients/{patient_id}", response_model=PatientResponse)
def update_patient(patient_id: str, updates: PatientUpdate, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.deleted_at.is_(None)
    ).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    update_data = updates.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(patient, key, value)
    patient.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(patient)
    return patient

@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: str, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    patient.deleted_at = datetime.utcnow()
    db.commit()
    return {"message": "Patient soft-deleted successfully"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)