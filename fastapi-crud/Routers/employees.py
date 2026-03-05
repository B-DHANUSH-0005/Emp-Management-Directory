from fastapi import APIRouter, HTTPException, Query, status, Path, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session
from typing import List, Optional
from models import Employee, EmployeeResponse, DepartmentInfo, Department, EmployeeUpdate, User 
from database import get_db
from Routers.auth import get_current_user 

router = APIRouter()

# --- 1. GET EMPLOYEES (With Pagination & Search) ---
@router.get("")
def get_employees(
    # current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    id: Optional[int] = Query(None),
    name: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    dept_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(6, ge=1, le=100)  # Default to 6 per page
):
    query = db.query(Employee)
    
    # Apply Filters
    if id and not isinstance(id, (int, float)):
        try: id = int(id)
        except: id = None
        
    if id:
        query = query.filter(Employee.employee_id == id)
    
    # Ensure name is a string and not a Query object
    search_name = str(name) if name and not hasattr(name, "default") else None
    if name and isinstance(name, str): search_name = name

    if search_name:
        # Smart Search: Check Name, Job Summary, and ID (if numeric)
        search_filters = [
            Employee.full_name.ilike(f"%{search_name}%"),
            Employee.job_summary.ilike(f"%{search_name}%")
        ]
        
        # If the search term is a number, try matching the employee_id exactly
        if search_name.isdigit():
            search_filters.append(Employee.employee_id == int(search_name))
            
        query = query.filter(or_(*search_filters))

    if description and isinstance(description, str):
        query = query.filter(Employee.job_summary.ilike(f"%{description}%"))
    if dept_id and isinstance(dept_id, int):
        query = query.filter(Employee.dept_id == dept_id)
    
    # Get total count BEFORE slicing for pagination
    total_count = query.count()
    
    # Apply Sorting and Pagination
    employees = query.order_by(Employee.employee_id).offset(skip).limit(limit).all()
    
    responses = []
    for emp in employees:
        # Manually construct department info to ensure it's a serializable dictionary
        dept_data = []
        if emp.department:
            dept_data.append({
                "id": emp.department.dept_id,
                "name": emp.department.dept_name
            })
            
        responses.append({
            "employee_id": int(emp.employee_id),
            "full_name": str(emp.full_name),
            "job_summary": str(emp.job_summary) if emp.job_summary else "",
            "salary": float(emp.salary) if emp.salary else 0.0,
            "currency": str(emp.currency) if emp.currency else "USD",
            "phone": str(emp.phone) if emp.phone else "",
            "blood_group": str(emp.blood_group) if emp.blood_group else "N/A",
            "departments": dept_data
        })
    
    return {
        "total": int(total_count),
        "data": responses,
        "page_size": int(limit),
        "skip": int(skip)
    }

# --- 2. GET SINGLE EMPLOYEE BY ID ---
@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee_by_id(employee_id: int = Path(..., gt=0), db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    dept_info = DepartmentInfo(id=emp.department.dept_id, name=emp.department.dept_name) if emp.department else None
    
    return EmployeeResponse(
        employee_id=emp.employee_id,
        full_name=emp.full_name,
        job_summary=emp.job_summary,
        salary=float(emp.salary) if emp.salary else 0.0,
        currency=emp.currency or "USD",
        phone=getattr(emp, 'phone', None),
        blood_group=getattr(emp, 'blood_group', None),
        departments=[dept_info] if dept_info else []
    )

# --- 3. CREATE EMPLOYEE ---
@router.post("")
def create_item(emp_data: dict, db: Session = Depends(get_db)):
    dept_list = emp_data.get("departments")
    dept_id = None
    
    if isinstance(dept_list, list) and len(dept_list) > 0:
        first_item = dept_list[0]
        dept_id = first_item.get("id") if isinstance(first_item, dict) else first_item
    elif dept_list:
        dept_id = dept_list
        
    new_emp = Employee(
        employee_id=emp_data.get("employee_id"),
        full_name=emp_data.get("name") or emp_data.get("full_name"),
        job_summary=emp_data.get("description") or emp_data.get("job_summary"),
        salary=emp_data.get("salary"),
        currency=emp_data.get("currency") or "USD",
        phone=emp_data.get("phone"),
        blood_group=emp_data.get("blood_group"),
        dept_id=dept_id
    )
    db.add(new_emp)
    db.commit()
    db.refresh(new_emp)
    return {"status": "Success", "data": new_emp}

# --- 4. UPDATE EMPLOYEE ---
@router.put("/{employee_id}")
def update_employee(employee_id: int, employee_update: dict, db: Session = Depends(get_db)):
    emp = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    if "full_name" in employee_update: emp.full_name = employee_update["full_name"]
    if "name" in employee_update: emp.full_name = employee_update["name"]
    if "job_summary" in employee_update: emp.job_summary = employee_update["job_summary"]
    if "description" in employee_update: emp.job_summary = employee_update["description"]
    if "salary" in employee_update: emp.salary = employee_update["salary"]
    if "currency" in employee_update: emp.currency = employee_update["currency"]
    if "phone" in employee_update: emp.phone = employee_update["phone"]
    if "blood_group" in employee_update: emp.blood_group = employee_update["blood_group"]
    
    if "departments" in employee_update:
        dept_list = employee_update["departments"]
        if isinstance(dept_list, list) and len(dept_list) > 0:
            first_item = dept_list[0]
            if isinstance(first_item, dict) and "id" in first_item:
                emp.dept_id = first_item["id"]
    
    db.commit()
    db.refresh(emp)
    return {"status": "Success", "data": {"id": emp.employee_id, "name": emp.full_name}}

# --- 5. DELETE EMPLOYEE ---
# @router.delete("", status_code=status.HTTP_200_OK, dependencies=[Depends(get_current_user)])
# def delete_employee(employee_id: int = Query(..., gt=0), db: Session = Depends(get_db)):
#     emp = db.query(Employee).filter(Employee.employee_id == employee_id).first()
#     if not emp:
#         raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
#     db.delete(emp)
#     db.commit()
#     return {"status": "Success", "message": f"Employee with ID {employee_id} deleted"}

from typing import Optional

@router.delete("/{employee_id}", status_code=status.HTTP_200_OK)
def delete_employee(
    employee_id: int, 
    db: Session = Depends(get_db)
):
    # --- DELETE ONE ITEM ---
    emp = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail=f"Employee with ID {employee_id} not found")
    
    db.delete(emp)
    db.commit()
    return {"status": "Success", "message": f"Employee with ID {employee_id} deleted"}

