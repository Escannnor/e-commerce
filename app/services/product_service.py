import math
from typing import Optional
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductListResponse
from app.db.redis import cache_get, cache_set, cache_delete, cache_delete_pattern


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, product_id: int) -> Optional[Product]:
        cache_key = f"product:{product_id}"
        cached = await cache_get(cache_key)
        if cached:
            return cached  # Return raw dict from cache for response

        result = await self.db.execute(
            select(Product).where(Product.id == product_id, Product.is_active == True)
        )
        product = result.scalar_one_or_none()
        if product:
            await cache_set(cache_key, {
                "id": product.id, "name": product.name, "sku": product.sku,
                "price": str(product.price), "stock": product.stock,
                "category": product.category, "description": product.description,
                "is_active": product.is_active,
                "created_at": product.created_at.isoformat(),
                "updated_at": product.updated_at.isoformat(),
            })
        return product

    async def list_products(
        self,
        page: int = 1,
        size: int = 20,
        category: Optional[str] = None,
        search: Optional[str] = None,
    ) -> ProductListResponse:
        query = select(Product).where(Product.is_active == True)

        if category:
            query = query.where(Product.category == category)
        if search:
            query = query.where(
                or_(Product.name.ilike(f"%{search}%"), Product.sku.ilike(f"%{search}%"))
            )

        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()

        query = query.offset((page - 1) * size).limit(size)
        result = await self.db.execute(query)
        products = result.scalars().all()

        return ProductListResponse(
            items=products,
            total=total,
            page=page,
            size=size,
            pages=math.ceil(total / size) if total else 0,
        )

    async def create(self, data: ProductCreate) -> Product:
        existing = await self.db.execute(
            select(Product).where(Product.sku == data.sku)
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="SKU already exists")

        product = Product(**data.model_dump())
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        await cache_delete_pattern("products:*")
        return product

    async def update(self, product_id: int, data: ProductUpdate) -> Product:
        product = await self._get_or_404(product_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        await self.db.flush()
        await self.db.refresh(product)
        await cache_delete(f"product:{product_id}")
        await cache_delete_pattern("products:*")
        return product

    async def delete(self, product_id: int) -> None:
        product = await self._get_or_404(product_id)
        product.is_active = False
        await self.db.flush()
        await cache_delete(f"product:{product_id}")

    async def _get_or_404(self, product_id: int) -> Product:
        result = await self.db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
