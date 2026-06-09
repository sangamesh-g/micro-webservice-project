from fastapi import APIRouter
from fastapi import Depends

from auth.dependencies import get_current_user

router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@router.get("/")
def list_orders(
    user=Depends(get_current_user),
):
    return {
        "message": "Orders fetched",
        "user": user,
    }


@router.get("/{order_id}")
def get_order(
    order_id: int,
    user=Depends(get_current_user),
):
    return {
        "order_id": order_id,
        "requested_by": user,
    }