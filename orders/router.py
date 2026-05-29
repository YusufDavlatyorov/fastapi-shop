from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from accounts.models import User
from accounts.auth import get_current_user
from orders.views import (
    add_to_cart, decrease_quantity, remove_from_cart,
    clear_cart, get_cart, get_cart_total,
    create_order, get_all_orders, get_order,
    get_user_orders, get_order_details,
    update_order_status, cancel_order,
    get_user_purchases, get_last_order, get_most_expensive_order,
    get_user_total_spent, get_user_orders_count,
    get_user_purchased_products, get_product_purchase_count
)
from orders.schemas import CartCreate, CartRead, OrderRead

cart_router = APIRouter(tags=['Cart'])
order_router = APIRouter(tags=["Orders"])
history_router = APIRouter(tags=['History'])



@cart_router.post("/cart/", response_model=CartRead, status_code=status.HTTP_201_CREATED)
def add(data: CartCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return add_to_cart(data, current_user.id, db)


@cart_router.patch("/cart/{product_id}/decrease", response_model=CartRead)
def decrease(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return decrease_quantity(product_id, current_user.id, db)


@cart_router.delete("/cart/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return remove_from_cart(product_id, current_user.id, db)


@cart_router.delete("/cart/", status_code=status.HTTP_204_NO_CONTENT)
def clear(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return clear_cart(current_user.id, db)


@cart_router.get("/cart/", response_model=list[CartRead])
def get(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_cart(current_user.id, db)


@cart_router.get("/cart/total")
def total(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_cart_total(current_user.id, db)



@order_router.post("/orders/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return create_order(current_user.id, db)


@order_router.get("/orders/")
def all_orders(
    db: Session = Depends(get_db),
    status: str | None = None,
    sort_by: str = "created_at",
    order: str = "desc",
    page: int = 1,
    limit: int = 10
):
    return get_all_orders(db, status, sort_by, order, page, limit)


@order_router.get("/orders/new")
def new_orders(db: Session = Depends(get_db)):
    return get_all_orders(db, status="pending")


@order_router.get("/orders/cancelled")
def cancelled_orders(db: Session = Depends(get_db)):
    return get_all_orders(db, status="cancelled")


@order_router.get("/orders/my")
def my_orders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_orders(current_user.id, db)


@order_router.get("/orders/{order_id}", response_model=OrderRead)
def one_order(order_id: int, db: Session = Depends(get_db)):
    return get_order(order_id, db)


@order_router.get("/orders/{order_id}/details")
def order_details(order_id: int, db: Session = Depends(get_db)):
    return get_order_details(order_id, db)


@order_router.patch("/orders/{order_id}/status", response_model=OrderRead)
def change_status(order_id: int, new_status: str, db: Session = Depends(get_db)):
    return update_order_status(order_id, new_status, db)


@order_router.patch("/orders/{order_id}/cancel", response_model=OrderRead)
def cancel(order_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return cancel_order(order_id, db)



@history_router.get("/history/")
def user_purchases(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_purchases(current_user.id, db)


@history_router.get("/history/last")
def last_order(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_last_order(current_user.id, db)


@history_router.get("/history/most-expensive")
def most_expensive(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_most_expensive_order(current_user.id, db)


@history_router.get("/history/total-spent")
def total_spent(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_total_spent(current_user.id, db)


@history_router.get("/history/count")
def orders_count(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_orders_count(current_user.id, db)


@history_router.get("/history/products")
def purchased_products(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_purchased_products(current_user.id, db)


@history_router.get("/history/products/{product_id}")
def product_purchase_count(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_product_purchase_count(current_user.id, product_id, db)