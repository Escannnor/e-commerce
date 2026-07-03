import math
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.user import User
from app.schemas.order import OrderCreate, OrderListResponse


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_order(self, user: User, data: OrderCreate) -> Order:
        total = 0
        items_to_create = []

        for item_data in data.items:
            product = await self._get_product(item_data.product_id)

            if product.stock < item_data.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for '{product.name}'. Available: {product.stock}",
                )

            product.stock -= item_data.quantity
            unit_price = product.price
            total += unit_price * item_data.quantity
            items_to_create.append(
                OrderItem(
                    product_id=product.id,
                    quantity=item_data.quantity,
                    unit_price=unit_price,
                )
            )

        order = Order(
            user_id=user.id,
            shipping_address=data.shipping_address,
            total_amount=total,
            items=items_to_create,
        )
        self.db.add(order)
        await self.db.flush()

        # Reload with relationships
        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order.id)
        )
        return result.scalar_one()

    async def get_order(self, order_id: int, user: User) -> Order:
        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        if order.user_id != user.id and not user.is_admin:
            raise HTTPException(status_code=403, detail="Not authorized")
        return order

    async def list_user_orders(
        self, user: User, page: int = 1, size: int = 20
    ) -> OrderListResponse:
        base_query = select(Order).where(Order.user_id == user.id)

        count = await self.db.execute(select(func.count()).select_from(base_query.subquery()))
        total = count.scalar()

        result = await self.db.execute(
            base_query
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        orders = result.scalars().all()

        return OrderListResponse(
            items=orders,
            total=total,
            page=page,
            size=size,
            pages=math.ceil(total / size) if total else 0,
        )

    async def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        result = await self.db.execute(
            select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        # Restore stock if cancelled
        if new_status == OrderStatus.CANCELLED and order.status != OrderStatus.CANCELLED:
            for item in order.items:
                product = await self._get_product(item.product_id)
                product.stock += item.quantity

        order.status = new_status
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def _get_product(self, product_id: int) -> Product:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id, Product.is_active == True)
        )
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
        return product
