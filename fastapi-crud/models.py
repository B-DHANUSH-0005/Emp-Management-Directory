from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from database import Base
from pydantic import BaseModel, Field  # Ensure this is here for BaseModel
from typing import List, Optional

# --- SQLAlchemy Models ---

class Department(Base):
    __tablename__ = "departments"
    dept_id = Column(Integer, primary_key=True, index=True)
    dept_name = Column(String, index=True)
    dept_salary = Column(Numeric(12, 2), default=0)
    employees = relationship("Employee", back_populates="department")

class Employee(Base):
    __tablename__ = "employees"
    employee_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    job_summary = Column(String)
    salary = Column(Numeric(12, 2))
    currency = Column(String, default="USD")
    phone = Column(String)
    blood_group = Column(String)
    dept_id = Column(Integer, ForeignKey("departments.dept_id"))
    department = relationship("Department", back_populates="employees")

# New: Manual User model for authentication (compatible with fastapi-users)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)

# --- Pydantic Models for API ---

class DepartmentInfo(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class EmployeeResponse(BaseModel):
    employee_id: int
    full_name: str
    job_summary: Optional[str] = None
    salary: float
    currency: str = "USD"
    phone: Optional[str] = None
    blood_group: Optional[str] = None
    departments: List[DepartmentInfo] = []

    class Config:
        from_attributes = True
        populate_by_name = True

class EmployeeCreate(BaseModel):
    name: str
    description: Optional[str] = None
    salary: float
    currency: str = "USD"
    phone: str
    blood_group: str
    dept_id: int

    class Config:
        from_attributes = True

class EmployeeUpdate(BaseModel):
    employee_id: int
    name: Optional[str] = None
    description: Optional[str] = None
    salary: Optional[float] = None
    currency: Optional[str] = "USD"
    phone: Optional[str] = None
    blood_group: Optional[str] = None
    departments: Optional[List[dict]] = None

    class Config:
        from_attributes = True

class DepartmentResponse(BaseModel):
    dept_id: int
    dept_name: str
    dept_salary: float

    class Config:
        from_attributes = True

# New: Pydantic schemas for User (required for fastapi-users v11)
class UserCreate(BaseModel):
    email: str
    password: str
    is_active: Optional[bool] = True
    is_superuser: Optional[bool] = False
    is_verified: Optional[bool] = False

class UserRead(BaseModel):
    id: int
    email: str
    is_active: bool
    is_superuser: bool
    is_verified: bool

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    password: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    is_verified: Optional[bool] = None