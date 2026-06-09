from fastapi import FastAPI

from routes.orders import router as orders_router
from routes.products import router as products_router

app = FastAPI(
    title="FastAPI Microservice",
    version="1.0.0",
)

app.include_router(orders_router, prefix="/api")
app.include_router(products_router, prefix="/api")


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }