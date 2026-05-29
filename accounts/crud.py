from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException
from .models import User
from .schemas import UserCreate
from .auth import hash_password, verify_password, create_access_token
from orders.models import Cart, Order, OrderItem
from category.models import Product


def get_users(db: Session):
    return db.query(User).all()


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_or_404(user_id: int, db: Session):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


def create_user(db: Session, user: UserCreate):
    if db.query(User).filter(User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username уже занят")

    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email уже занят")

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def login_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный username или пароль")

    token = create_access_token(data={"user_id": user.id})
    return {"access_token": token, "token_type": "bearer"}


def delete_user(db: Session, user_id: int):
    user_db = get_user(db, user_id)
    if user_db is None:
        return None
    db.delete(user_db)
    db.commit()
    return user_db


def get_purchase_history(user_id: int, db: Session):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
        .order_by(Order.created_at.desc())
    ).scalars().all()

    if not orders:
        return []

    result = []
    for order in orders:
        items = db.execute(
            select(OrderItem).where(OrderItem.order_id == order.id)
        ).scalars().all()

        order_items = []
        for item in items:
            product = db.get(Product, item.product_id)
            order_items.append({
                "product_id": item.product_id,
                "title": product.title if product else "Товар удалён",
                "quantity": item.quantity,
                "price_at_purchase": item.price_at_purchase,
                "subtotal": item.price_at_purchase * item.quantity
            })

        result.append({
            "order_id": order.id,
            "status": order.status,
            "total_price": order.total_price,
            "created_at": order.created_at,
            "items": order_items
        })

    return result


def get_user_stats(user_id: int, db: Session):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    order_ids = [order.id for order in orders]

    items = db.execute(
        select(OrderItem).where(OrderItem.order_id.in_(order_ids))
    ).scalars().all() if order_ids else []

    return {
        "user_id": user_id,
        "orders_count": len(orders),
        "total_spent": sum(order.total_price for order in orders),
        "unique_products_bought": len(set(item.product_id for item in items)),
        "total_items_bought": sum(item.quantity for item in items)
    }


def get_total_spent(user_id: int, db: Session):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    return {"user_id": user_id, "total_spent": sum(o.total_price for o in orders)}


def get_user_cart(user_id: int, db: Session):
    items = db.execute(
        select(Cart).where(Cart.user_id == user_id)
    ).scalars().all()

    if not items:
        return {"items": [], "total": 0.0}

    result = []
    total = 0.0
    for item in items:
        product = db.get(Product, item.product_id)
        subtotal = product.price * item.quantity
        total += subtotal
        result.append({
            "cart_item_id": item.id,
            "product_id": item.product_id,
            "title": product.title,
            "price": product.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    return {"items": result, "total": total}