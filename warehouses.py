from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from database import Warehouse, Base, engine, get_db

Base.metadata.create_all(bind=engine)
router = APIRouter()

class WarehouseCreate(BaseModel):
    name: str = Field(..., example="Depozit Cluj")
    location: str = Field(..., example="Str. Industriei 5, Cluj")
    capacity: float = Field(..., example=1500.0)
    manager_name: Optional[str] = Field(None, example="Ion Popescu")
    phone: Optional[str] = Field(None, example="0740123456")

class WarehousePatch(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    capacity: Optional[float] = None
    manager_name: Optional[str] = None
    phone: Optional[str] = None

class WarehousePut(BaseModel):
    name: str
    location: str
    capacity: float
    manager_name: Optional[str] = None
    phone: Optional[str] = None

class WarehouseOut(BaseModel):
    id: int
    name: str
    location: str
    capacity: float
    manager_name: Optional[str]
    phone: Optional[str]

    class Config:
        from_attributes = True

@router.post("/warehouses", response_model=WarehouseOut, status_code=201)
def create_warehouse(data: WarehouseCreate, db: Session = Depends(get_db)):
    depozit = Warehouse(
        name=data.name,
        location=data.location,
        capacity=data.capacity,
        manager_name=data.manager_name,
        phone=data.phone
    )
    db.add(depozit)
    db.commit()
    db.refresh(depozit)
    return depozit

@router.get("/warehouses", response_model=List[WarehouseOut])
def get_all_warehouses(db: Session = Depends(get_db)):
    return db.query(Warehouse).all()

@router.get("/warehouses/{warehouse_id}", response_model=WarehouseOut)
def get_one_warehouse(warehouse_id: int, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    return depozit

@router.patch("/warehouses/{warehouse_id}", response_model=WarehouseOut)
def partial_update_warehouse(warehouse_id: int, data: WarehousePatch, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    campuri = data.model_dump(exclude_unset=True)
    for camp, valoare in campuri.items():
        setattr(depozit, camp, valoare)
    db.commit()
    db.refresh(depozit)
    return depozit

@router.put("/warehouses/{warehouse_id}", response_model=WarehouseOut)
def full_update_warehouse(warehouse_id: int, data: WarehousePut, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    depozit.name = data.name
    depozit.location = data.location
    depozit.capacity = data.capacity
    depozit.manager_name = data.manager_name
    depozit.phone = data.phone
    db.commit()
    db.refresh(depozit)
    return depozit