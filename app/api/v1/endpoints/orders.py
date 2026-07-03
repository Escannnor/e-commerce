from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.order import OrderCreate, OrderResponse, OrderListResponse, OrderStatusUpdate
from app.services.order_service import OrderService
from app.core.security import get_current_active_user, get_current_admin
from app.core.config import settings
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    data: OrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Place a new order."""
    return await OrderService(db).create_order(current_user, data)


@router.get("/", response_model=OrderListResponse)
async def list_my_orders(
    page: int = Query(1, ge=1),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=settings.MAX_PAGE_SIZE),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """List the current user's orders."""
    return await OrderService(db).list_user_orders(current_user, page, size)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get a specific order (owner or admin only)."""
    return await OrderService(db).get_order(order_id, current_user)


@router.patch("/{order_id}/status", response_model=OrderResponse,
              dependencies=[Depends(get_current_admin)])
async def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update order status (admin only)."""
    return await OrderService(db).update_status(order_id, data.status)
