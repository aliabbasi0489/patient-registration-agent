from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
import re

class PatientCreate(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: Optional[str] = None
    date_of_birth: str
    sex: str  # Male, Female, Other, Decline to Answer
    phone_number: str
    email: Optional[str] = None
    address_line_1: str
    address_line_2: Optional[str] = None
    city: str
    state: str
    zip_code: str
    insurance_provider: Optional[str] = None
    insurance_member_id: Optional[str] = None
    preferred_language: Optional[str] = "English"
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    
    @field_validator('first_name')
    def validate_name(cls, v):
        if v and not re.match(r"^[a-zA-Z\s\-']+$", v):
            raise ValueError('Name must contain only letters, spaces, hyphens, or apostrophes')
        return v.strip()
    
    @field_validator('date_of_birth')
    def validate_dob(cls, v):
        # Basic MM/DD/YYYY validation
        pattern = r'^(0[1-9]|1[0-2])/(0[1-9]|[12][0-9]|3[01])/(19|20)\d{2}$'
        if not re.match(pattern, v):
            raise ValueError('Date must be in MM/DD/YYYY format')
        return v
    
    @field_validator('phone_number')
    def validate_phone(cls, v):
        # Strip non-digits
        cleaned = re.sub(r'\D', '', v)
        if len(cleaned) != 10:
            raise ValueError('Phone number must be 10 digits')
        return cleaned
    
    @field_validator('email')
    def validate_email(cls, v):
        if v:
            pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(pattern, v):
                raise ValueError('Invalid email format')
        return v
    
    @field_validator('state')
    def validate_state(cls, v):
        states = ['AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 
                  'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD', 
                  'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ', 
                  'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC', 
                  'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY']
        if v.upper() not in states:
            raise ValueError('Invalid 2-letter state code')
        return v.upper()
    
    @field_validator('zip_code')
    def validate_zip(cls, v):
        if not re.match(r'^\d{5}(-\d{4})?$', v):
            raise ValueError('Zip code must be 5 digits or ZIP+4 format')
        return v

class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    sex: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    address_line_1: Optional[str] = None
    address_line_2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    insurance_provider: Optional[str] = None
    insurance_member_id: Optional[str] = None
    preferred_language: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None

class PatientResponse(BaseModel):
    id: str
    first_name: str
    last_name: Optional[str]
    date_of_birth: str
    sex: str
    phone_number: str
    email: Optional[str]
    address_line_1: str
    address_line_2: Optional[str]
    city: str
    state: str
    zip_code: str
    insurance_provider: Optional[str]
    insurance_member_id: Optional[str]
    preferred_language: str
    emergency_contact_name: Optional[str]
    emergency_contact_phone: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True