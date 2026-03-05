from fastapi import APIRouter, HTTPException, Query, status, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from models import Department, DepartmentResponse  # Add DepartmentResponse
from database import get_db

router = APIRouter()

@router.get("", response_model=List[DepartmentResponse])  # Changed to DepartmentResponse
def get_departments(
    db: Session = Depends(get_db),
    id: Optional[int] = Query(None),
    name: Optional[str] = Query(None)
):
    query = db.query(Department)
    if id:
        query = query.filter(Department.dept_id == id)
    if name:
        query = query.filter(Department.dept_name.ilike(f"%{name}%"))
    
    return query.all()  # This will be serialized using DepartmentResponse

# The rest of the file remains the same

@router.post("", status_code=status.HTTP_201_CREATED)
def create_department(new_dept: dict, db: Session = Depends(get_db)):
    dept = Department(
        dept_id=new_dept["id"],
        dept_name=new_dept["name"],
        dept_salary=new_dept.get("salary", 0)
    )
    db.add(dept)
    db.commit()
    return {"status": "Success", "data": dept}

@router.put("", status_code=status.HTTP_200_OK)
def update_department(updated_dept: dict, db: Session = Depends(get_db)):
    target_id = updated_dept["id"]
    dept = db.query(Department).filter(Department.dept_id == target_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail=f"Department with ID {target_id} not found")
    
    dept.dept_name = updated_dept.get("name", dept.dept_name)
    dept.dept_salary = updated_dept.get("salary", dept.dept_salary)
    db.commit()
    return {"status": "Success", "data": dept}

@router.delete("", status_code=status.HTTP_200_OK)
def delete_department(id: int = Query(..., gt=0), db: Session = Depends(get_db)):
    dept = db.query(Department).filter(Department.dept_id == id).first()
    if not dept:
        raise HTTPException(status_code=404, detail=f"Department with ID {id} not found.")
    
    db.delete(dept)
    db.commit()
    return {"status": "Success", "message": f"Department {id} removed."}