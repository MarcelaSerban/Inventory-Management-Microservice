from fastapi import FastAPI
from warehouses import router
from suppliers import router as suppliers_router
from products import router as products_router
from inventory import router as inventory_router


app = FastAPI(
    title="Warehouse Management",
    description="Gestionarea depozitelor",
    version="1.0.0"
)

app.include_router(router, prefix="/api")
app.include_router(suppliers_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(inventory_router, prefix="/api")