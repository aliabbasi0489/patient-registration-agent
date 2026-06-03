from sqlalchemy import create_engine, Column, String, DateTime, Boolean, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import uuid

Base = declarative_base()

class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    first_name = Column(String, nullable=False)
    last_name = Column(String)
    date_of_birth = Column(String, nullable=False)  # MM/DD/YYYY format
    sex = Column(String, nullable=False)  # Male, Female, Other, Decline to Answer
    phone_number = Column(String, nullable=False, unique=True)
    email = Column(String)
    address_line_1 = Column(String, nullable=False)
    address_line_2 = Column(String)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)  # 2-letter code
    zip_code = Column(String, nullable=False)
    insurance_provider = Column(String)
    insurance_member_id = Column(String)
    preferred_language = Column(String, default="English")
    emergency_contact_name = Column(String)
    emergency_contact_phone = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)  # Soft delete
    
    @property
    def is_deleted(self):
        return self.deleted_at is not None

engine = create_engine("sqlite:///patients.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)