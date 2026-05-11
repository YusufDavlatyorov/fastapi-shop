from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from orders.models import Cart, Order, OrderItem
from orders.schemas import CartCreate, OrderRead
from category.models import Product
from accounts.models import User



def add_to_cart(data: CartCreate, user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    product = db.get(Product, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    if product.stock == 0:
        raise HTTPException(status_code=400, detail="Товара нет в наличии")

    if data.quantity < 1:
        raise HTTPException(status_code=400, detail="Количество не может быть меньше 1")

    cart_item = db.execute(
        select(Cart).where(Cart.user_id == user_id, Cart.product_id == data.product_id)
    ).scalar_one_or_none()

    if cart_item:
        new_quantity = cart_item.quantity + data.quantity
        if new_quantity > product.stock:
            raise HTTPException(status_code=400, detail=f"На складе только {product.stock} шт.")
        cart_item.quantity = new_quantity
        db.commit()
        db.refresh(cart_item)
        return cart_item

    if data.quantity > product.stock:
        raise HTTPException(status_code=400, detail=f"На складе только {product.stock} шт.")

    new_item = Cart(user_id=user_id, product_id=data.product_id, quantity=data.quantity)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


def decrease_quantity(product_id: int, user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    cart_item = db.execute(
        select(Cart).where(Cart.user_id == user_id, Cart.product_id == product_id)
    ).scalar_one_or_none()

    if not cart_item:
        raise HTTPException(status_code=404, detail="Товар не найден в корзине")

    if cart_item.quantity <= 1:
        raise HTTPException(status_code=400, detail="Количество не может быть меньше 1, удалите товар")

    cart_item.quantity -= 1
    db.commit()
    db.refresh(cart_item)
    return cart_item


def remove_from_cart(product_id: int, user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    cart_item = db.execute(
        select(Cart).where(Cart.user_id == user_id, Cart.product_id == product_id)
    ).scalar_one_or_none()

    if not cart_item:
        raise HTTPException(status_code=404, detail="Товар не найден в корзине")

    db.delete(cart_item)
    db.commit()


def clear_cart(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    items = db.execute(
        select(Cart).where(Cart.user_id == user_id)
    ).scalars().all()

    if not items:
        raise HTTPException(status_code=404, detail="Корзина уже пуста")

    for item in items:
        db.delete(item)
    db.commit()


def get_cart(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    items = db.execute(
        select(Cart).where(Cart.user_id == user_id)
    ).scalars().all()
    return items


def get_cart_total(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    items = db.execute(
        select(Cart).where(Cart.user_id == user_id)
    ).scalars().all()

    if not items:
        raise HTTPException(status_code=404, detail="Корзина пуста")

    result = []
    total = 0.0

    for item in items:
        product = db.get(Product, item.product_id)
        subtotal = product.price * item.quantity
        total += subtotal
        result.append({
            "product_id": item.product_id,
            "title": product.title,
            "price": product.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    return {"items": result, "total": total}



def create_order(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    cart_items = db.execute(
        select(Cart).where(Cart.user_id == user_id)
    ).scalars().all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Корзина пуста")

    for item in cart_items:
        product = db.get(Product, item.product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"Товар {item.product_id} не найден")
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Товар '{product.title}' доступен только в количестве {product.stock} шт."
            )

    order = Order(user_id=user_id, total_price=0.0, status="pending")
    db.add(order)
    db.flush()  

    total = 0.0

    for item in cart_items:
        product = db.get(Product, item.product_id)

        price_at_purchase = product.price
        subtotal = price_at_purchase * item.quantity
        total += subtotal

        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price_at_purchase=price_at_purchase
        )
        db.add(order_item)
        product.stock -= item.quantity
        db.delete(item)

    order.total_price = total
    db.commit()
    db.refresh(order)
    return order


def get_all_orders(
    db: Session,
    status: str | None = None,
    sort_by: str = "created_at",
    order: str = "desc",
    page: int = 1,
    limit: int = 10
):
    query = select(Order)

    if status:
        query = query.where(Order.status == status)

    if sort_by == "total_price":
        query = query.order_by(Order.total_price.desc() if order == "desc" else Order.total_price.asc())
    else:
        query = query.order_by(Order.created_at.desc() if order == "desc" else Order.created_at.asc())

    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    return db.execute(query).scalars().all()


def get_order(order_id: int, db: Session):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return order


def get_user_orders(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return db.execute(
        select(Order).where(Order.user_id == user_id)
    ).scalars().all()


def get_order_details(order_id: int, db: Session):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    items = db.execute(
        select(OrderItem).where(OrderItem.order_id == order_id)
    ).scalars().all()

    result = []
    for item in items:
        product = db.get(Product, item.product_id)
        result.append({
            "product_id": item.product_id,
            "title": product.title if product else "Товар удалён",
            "quantity": item.quantity,
            "price_at_purchase": item.price_at_purchase,
            "subtotal": item.price_at_purchase * item.quantity
        })

    return {"order_id": order.id, "status": order.status, "total_price": order.total_price, "items": result}


def update_order_status(order_id: int, new_status: str, db: Session):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    allowed = ["pending", "paid", "shipped", "cancelled"]
    if new_status not in allowed:
        raise HTTPException(status_code=400, detail=f"Статус должен быть одним из: {allowed}")

    order.status = new_status
    db.commit()
    db.refresh(order)
    return order


def cancel_order(order_id: int, db: Session):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")

    if order.status == "cancelled":
        raise HTTPException(status_code=400, detail="Заказ уже отменён")
    items = db.execute(
        select(OrderItem).where(OrderItem.order_id == order_id)
    ).scalars().all()

    for item in items:
        product = db.get(Product, item.product_id)
        if product:
            product.stock += item.quantity

    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    return order

def get_user_purchases(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    orders = db.execute(
        select(Order).where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    if not orders:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    return orders


def get_last_order(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    order = db.execute(
        select(Order)
        .where(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .limit(1)
    ).scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    return order


def get_most_expensive_order(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    order = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
        .order_by(Order.total_price.desc())
        .limit(1)
    ).scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    return order


def get_user_total_spent(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    orders = db.execute(
        select(Order).where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    if not orders:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    total = sum(order.total_price for order in orders)
    return {"user_id": user_id, "total_spent": total}


def get_user_orders_count(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    orders = db.execute(
        select(Order).where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    return {"user_id": user_id, "orders_count": len(orders)}


def get_user_purchased_products(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    orders = db.execute(
        select(Order).where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    if not orders:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    order_ids = [order.id for order in orders]

    items = db.execute(
        select(OrderItem).where(OrderItem.order_id.in_(order_ids))
    ).scalars().all()

    result = []
    seen = set()

    for item in items:
        if item.product_id not in seen:
            product = db.get(Product, item.product_id)
            result.append({
                "product_id": item.product_id,
                "title": product.title if product else "Товар удалён"
            })
            seen.add(item.product_id)

    return result


def get_product_purchase_count(user_id: int, product_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    orders = db.execute(
        select(Order).where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    if not orders:
        raise HTTPException(status_code=404, detail="Заказов не найдено")

    order_ids = [order.id for order in orders]

    items = db.execute(
        select(OrderItem).where(
            OrderItem.order_id.in_(order_ids),
            OrderItem.product_id == product_id
        )
    ).scalars().all()

    total_quantity = sum(item.quantity for item in items)
    times_ordered = len(items)

    product = db.get(Product, product_id)

    return {
        "user_id": user_id,
        "product_id": product_id,
        "title": product.title if product else "Товар удалён",
        "times_ordered": times_ordered,
        "total_quantity": total_quantity
    }