from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from database import Base, engine, get_db
from sqlalchemy.sql import func

class Supplier(Base):
    __tablename__ = "suppliers"

    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String(100), nullable=False)
    contact_name = Column(String(100))
    email        = Column(String(100))
    phone        = Column(String(20))
    address      = Column(String(200))
    created_at   = Column(DateTime, server_default=func.now())

Base.metadata.create_all(bind=engine)
router = APIRouter()

class SupplierCreate(BaseModel):
    name:         str           = Field(..., example="Tech Supply SRL")
    contact_name: Optional[str] = Field(None, example="Maria Ionescu")
    email:        Optional[str] = Field(None, example="contact@techsupply.ro")
    phone:        Optional[str] = Field(None, example="0213456789")
    address:      Optional[str] = Field(None, example="Str. Victoriei 10, Bucuresti")

class SupplierPatch(BaseModel):
    name:         Optional[str] = None
    contact_name: Optional[str] = None
    email:        Optional[str] = None
    phone:        Optional[str] = None
    address:      Optional[str] = None

class SupplierPut(BaseModel):
    name:         str
    contact_name: Optional[str] = None
    email:        Optional[str] = None
    phone:        Optional[str] = None
    address:      Optional[str] = None

class SupplierOut(BaseModel):
    id:           int
    name:         str
    contact_name: Optional[str]
    email:        Optional[str]
    phone:        Optional[str]
    address:      Optional[str]

    class Config:
        from_attributes = True

@router.post("/suppliers", response_model=SupplierOut, status_code=201)
def create_supplier(data: SupplierCreate, db: Session = Depends(get_db)):
    furnizor = Supplier(**data.model_dump())
    db.add(furnizor)
    db.commit()
    db.refresh(furnizor)
    return furnizor

@router.get("/suppliers", response_model=List[SupplierOut])
def get_all_suppliers(db: Session = Depends(get_db)):
    return db.query(Supplier).all()

@router.get("/suppliers/{supplier_id}", response_model=SupplierOut)
def get_one_supplier(supplier_id: int, db: Session = Depends(get_db)):
    furnizor = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not furnizor:
        raise HTTPException(status_code=404, detail="Furnizorul nu exista!")
    return furnizor

@router.patch("/suppliers/{supplier_id}", response_model=SupplierOut)
def partial_update_supplier(supplier_id: int, data: SupplierPatch, db: Session = Depends(get_db)):
    furnizor = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not furnizor:
        raise HTTPException(status_code=404, detail="Furnizorul nu exista!")
    for camp, valoare in data.model_dump(exclude_unset=True).items():
        setattr(furnizor, camp, valoare)
    db.commit()
    db.refresh(furnizor)
    return furnizor

@router.put("/suppliers/{supplier_id}", response_model=SupplierOut)
def full_update_supplier(supplier_id: int, data: SupplierPut, db: Session = Depends(get_db)):
    furnizor = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if not furnizor:
        raise HTTPException(status_code=404, detail="Furnizorul nu exista!")
    for camp, valoare in data.model_dump().items():
        setattr(furnizor, camp, valoare)
    db.commit()
    db.refresh(furnizor)
    return furnizor