from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List
from database import Base, engine, get_db, Warehouse
from products import Product
from sqlalchemy.sql import func

class Inventory(Base):
    __tablename__ = "inventory"

    id           = Column(Integer, primary_key=True, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    product_id   = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity     = Column(Float, default=0, nullable=False)
    updated_at   = Column(DateTime, server_default=func.now(), onupdate=func.now())

Base.metadata.create_all(bind=engine)
router = APIRouter()

class InventoryOut(BaseModel):
    id:           int
    warehouse_id: int
    product_id:   int
    quantity:     float
    updated_at:   Optional[str]

    class Config:
        from_attributes = True

class QuantityChange(BaseModel):
    quantity: float = Field(..., gt=0, example=10.0)

class TransferRequest(BaseModel):
    target_warehouse_id: int   = Field(..., example=2)
    quantity:            float = Field(..., gt=0, example=5.0)


def get_inventory_item(db, warehouse_id, product_id):
    item = db.query(Inventory).filter(
        Inventory.warehouse_id == warehouse_id,
        Inventory.product_id == product_id
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Produsul nu exista in acest depozit!")
    return item


# 1. GET toate produsele din stoc
@router.get("/warehouses/{warehouse_id}/inventory", response_model=List[InventoryOut])
def get_inventory(warehouse_id: int, db: Session = Depends(get_db)):
    depozit = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    if not depozit:
        raise HTTPException(status_code=404, detail="Depozitul nu exista!")
    return db.query(Inventory).filter(Inventory.warehouse_id == warehouse_id).all()


# 2. GET un produs din stoc
@router.get("/warehouses/{warehouse_id}/inventory/{product_id}", response_model=InventoryOut)
def get_inventory_product(warehouse_id: int, product_id: int, db: Session = Depends(get_db)):
    return get_inventory_item(db, warehouse_id, product_id)


# 3. POST increase - adauga stoc
@router.post("/warehouses/{warehouse_id}/inventory/{product_id}/increase", response_model=InventoryOut)
def increase_stock(warehouse_id: int, product_id: int, data: QuantityChange, db: Session = Depends(get_db)):
    produs = db.query(Product).filter(Product.id == product_id).first()
    if not produs:
        raise HTTPException(status_code=404, detail="Produsul nu exista!")

    item = db.query(Inventory).filter(
        Inventory.warehouse_id == warehouse_id,
        Inventory.product_id == product_id
    ).first()

    if not item:
        item = Inventory(warehouse_id=warehouse_id, product_id=product_id, quantity=0)
        db.add(item)

    item.quantity += data.quantity
    db.commit()
    db.refresh(item)
    return item


# 4. POST decrease - scade stoc
@router.post("/warehouses/{warehouse_id}/inventory/{product_id}/decrease", response_model=InventoryOut)
def decrease_stock(warehouse_id: int, product_id: int, data: QuantityChange, db: Session = Depends(get_db)):
    item = get_inventory_item(db, warehouse_id, product_id)

    if item.quantity < data.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Stoc insuficient! Disponibil: {item.quantity}"
        )

    item.quantity -= data.quantity
    db.commit()
    db.refresh(item)
    return item


# 5. POST transfer - muta stoc intre depozite
@router.post("/warehouses/{warehouse_id}/inventory/{product_id}/transfer", response_model=InventoryOut)
def transfer_stock(warehouse_id: int, product_id: int, data: TransferRequest, db: Session = Depends(get_db)):
    if warehouse_id == data.target_warehouse_id:
        raise HTTPException(status_code=400, detail="Nu poti transfera in acelasi depozit!")

    target = db.query(Warehouse).filter(Warehouse.id == data.target_warehouse_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Depozitul destinatie nu exista!")

    sursa = get_inventory_item(db, warehouse_id, product_id)
    if sursa.quantity < data.quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Stoc insuficient! Disponibil: {sursa.quantity}"
        )

    sursa.quantity -= data.quantity

    destinatie = db.query(Inventory).filter(
        Inventory.warehouse_id == data.target_warehouse_id,
        Inventory.product_id == product_id
    ).first()

    if not destinatie:
        destinatie = Inventory(warehouse_id=data.target_warehouse_id, product_id=product_id, quantity=0)
        db.add(destinatie)

    destinatie.quantity += data.quantity
    db.commit()
    db.refresh(sursa)
    return sursa