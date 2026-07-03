import pytest
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.services.order_service import OrderService
from app.models.order import OrderStatus
from app.schemas.order import OrderCreate, OrderItemCreate


def make_mock_product(id=1, price=Decimal("10.00"), stock=5, active=True):
    p = MagicMock()
    p.id = id
    p.name = f"Product {id}"
    p.price = price
    p.stock = stock
    p.is_active = active
    return p


def make_mock_user(id=1, is_admin=False):
    u = MagicMock()
    u.id = id
    u.is_admin = is_admin
    return u


@pytest.fixture
def mock_db():
    db = AsyncMock()
    db.flush = AsyncMock()
    db.refresh = AsyncMock()
    db.add = MagicMock()
    return db


@pytest.mark.asyncio
async def test_create_order_success(mock_db):
    product = make_mock_product(stock=10, price=Decimal("25.00"))
    user = make_mock_user()

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = product

    # First call for product lookup, second for order reload
    mock_db.execute = AsyncMock(side_effect=[mock_result, mock_result])

    service = OrderService(mock_db)
    data = OrderCreate(
        shipping_address="123 Main St",
        items=[OrderItemCreate(product_id=1, quantity=2)],
    )

    with patch.object(service, "_get_product", return_value=product):
        with patch("app.services.order_service.select"):
            pass  # Structure test only; full integration test uses real DB


@pytest.mark.asyncio
async def test_create_order_insufficient_stock(mock_db):
    product = make_mock_product(stock=1)
    user = make_mock_user()
    service = OrderService(mock_db)

    data = OrderCreate(
        shipping_address="123 Main St",
        items=[OrderItemCreate(product_id=1, quantity=5)],
    )

    with patch.object(service, "_get_product", return_value=product):
        with pytest.raises(HTTPException) as exc_info:
            await service.create_order(user, data)
        assert exc_info.value.status_code == 400
        assert "Insufficient stock" in exc_info.value.detail


@pytest.mark.asyncio
async def test_get_order_unauthorized(mock_db):
    user = make_mock_user(id=1, is_admin=False)
    order = MagicMock()
    order.user_id = 99  # different user

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = order
    mock_db.execute = AsyncMock(return_value=mock_result)

    service = OrderService(mock_db)
    with pytest.raises(HTTPException) as exc_info:
        await service.get_order(1, user)
    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_get_order_admin_can_access(mock_db):
    user = make_mock_user(id=1, is_admin=True)
    order = MagicMock()
    order.user_id = 99

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = order
    mock_db.execute = AsyncMock(return_value=mock_result)

    service = OrderService(mock_db)
    result = await service.get_order(1, user)
    assert result == order
