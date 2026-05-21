from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from database import Base, engine, get_db, Warehouse
from sqlalchemy.sql import func

class Product(Base):
    __tablename__ = "products"

    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String(100), nullable=False)
    sku          = Column(String(50), nullable=False)
    description  = Column(String(500))
    price        = Column(Float, nullable=False)
    quantity     = Column(Float, default=0)
    unit         = Column(String(20), default="buc")
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    created_at   = Column(DateTime, server_default=func.now())

Base.metadata.create_all(bind=engine)
router = APIRouter()

class ProductCreate(BaseModel):
    name:        str           = Field(..., example="Laptop Dell")
    sku:         str           = Field(..., example="DELL-001")
    description: Optional[str] = Field(None, example="Laptop 15 inch")
    price:       float         = Field(..., example=4999.99)
    quantity:    float         = Field(0, example=10.0)
    unit:        str           = Field("buc", example="buc")

class ProductPatch(BaseModel):
    name:        Optional[str]   = None
    description: Optional[str]   = None
    price:       Optional[float] = None
    quantity:    Optional[float] = None
    unit:        Optional[str]   = None

class ProductPut(BaseModel):
    name:        str
    sku:         str
    description: Optional[str] = None
    price:       float
    quantity:    float         = 0
    unit:        str           = "buc"

class ProductOut(BaseModel):
    id:           int
    name:         str
    sku:          str
    description:  Optional[str]
    price:        float
    quantity:     float
    unit:         str
    warehouse_id: int

    class Config:
        from_attributes = True

# 1. POST
@router.post("/warehouses/{warehouse_id}/products", response_model=ProductOut, status_code=201)
def create_product(warehouse_id: int, data: ProductCreate, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    produs = Product(**data.model_dump(), warehouse_id=warehouse_id)
    db.add(produs)
    db.commit()
    db.refresh(produs)
    return produs

# 2. GET toate
@router.get("/warehouses/{warehouse_id}/products", response_model=List[ProductOut])
def get_all_products(warehouse_id: int, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    return db.query(Product).filter(Product.warehouse_id == warehouse_id).all()

# 3. GET unul
@router.get("/warehouses/{warehouse_id}/products/{product_id}", response_model=ProductOut)
def get_one_product(warehouse_id: int, product_id: int, db: Session = Depends(get_db)):
    produs = db.query(Product).filter(
        Product.id == product_id,
        Product.warehouse_id == warehouse_id
    ).first()
    if not produs:
        raise HTTPException(status_code=404, detail="Produsul nu exista!")
    return produs

# 4. PATCH
@router.patch("/warehouses/{warehouse_id}/products/{product_id}", response_model=ProductOut)
def partial_update_product(warehouse_id: int, product_id: int, data: ProductPatch, db: Session = Depends(get_db)):
    produs = db.query(Product).filter(
        Product.id == product_id,
        Product.warehouse_id == warehouse_id
    ).first()
    if not produs:
        raise HTTPException(status_code=404, detail="Produsul nu exista!")
    for camp, valoare in data.model_dump(exclude_unset=True).items():
        setattr(produs, camp, valoare)
    db.commit()
    db.refresh(produs)
    return produs

# 5. PUT
@router.put("/warehouses/{warehouse_id}/products/{product_id}", response_model=ProductOut)
def full_update_product(warehouse_id: int, product_id: int, data: ProductPut, db: Session = Depends(get_db)):
    produs = db.query(Product).filter(
        Product.id == product_id,
        Product.warehouse_id == warehouse_id
    ).first()
    if not produs:
        raise HTTPException(status_code=404, detail="Produsul nu exista!")
    for camp, valoare in data.model_dump().items():
        setattr(produs, camp, valoare)
    db.commit()
    db.refresh(produs)
    return produs

# 6. DELETE
@router.delete("/warehouses/{warehouse_id}/products/{product_id}", status_code=204)
def delete_product(warehouse_id: int, product_id: int, db: Session = Depends(get_db)):
    produs = db.query(Product).filter(
        Product.id == product_id,
        Product.warehouse_id == warehouse_id
    ).first()
    if not produs:
        raise HTTPException(status_code=404, detail="Produsul nu exista!")
    db.delete(produs)
    db.commit()