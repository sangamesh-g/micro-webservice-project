from fastapi import APIRouter
from fastapi import Depends

from auth.dependencies import get_current_user

router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.get("/")
def list_products(
    user=Depends(get_current_user),
):
    return {
        "products": [
            {
                "id": 1,
                "name": "Laptop",
            },
            {
                "id": 2,
                "name": "Phone",
            },
        ],
        "user": user,
    }