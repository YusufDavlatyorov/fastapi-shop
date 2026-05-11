from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import User
from .schemas import UserCreate, UserRead
from orders.models import Cart, Order, OrderItem
from category.models import Product


def get_users(db: Session):
    return db.query(User).all()


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def create_user(db: Session, user: UserCreate):
    new_user = User(name=user.name, age=user.age)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def update_user(db: Session, user: UserCreate, user_id: int):
    user_db = get_user(db, user_id)
    if user_db is None:
        return None
    user_db.name = user.name
    user_db.age = user.age
    db.commit()
    db.refresh(user_db)
    return user_db


def delete_user(db: Session, user_id: int):
    user_db = get_user(db, user_id)
    if user_db is None:
        return None
    db.delete(user_db)
    db.commit()
    return user_db


# ==================== ИСТОРИЯ ПОКУПОК ====================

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


# ==================== СТАТИСТИКА ====================

def get_user_stats(user_id: int, db: Session):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    total_spent = sum(order.total_price for order in orders)
    orders_count = len(orders)

    order_ids = [order.id for order in orders]
    items = db.execute(
        select(OrderItem).where(OrderItem.order_id.in_(order_ids))
    ).scalars().all() if order_ids else []

    unique_products = len(set(item.product_id for item in items))
    total_items = sum(item.quantity for item in items)

    return {
        "user_id": user_id,
        "orders_count": orders_count,
        "total_spent": total_spent,
        "unique_products_bought": unique_products,
        "total_items_bought": total_items
    }


# ==================== СУММА ВСЕХ ПОКУПОК ====================

def get_total_spent(user_id: int, db: Session):
    orders = db.execute(
        select(Order)
        .where(Order.user_id == user_id, Order.status != "cancelled")
    ).scalars().all()

    total = sum(order.total_price for order in orders)
    return {"user_id": user_id, "total_spent": total}


# ==================== ТЕКУЩАЯ КОРЗИНА ====================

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