from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from orders.views import (
    add_to_cart, decrease_quantity, remove_from_cart,
    clear_cart, get_cart, get_cart_total,
    create_order, get_all_orders, get_order,
    get_user_orders, get_order_details,
    update_order_status, cancel_order
)
from orders.schemas import CartCreate, CartRead, OrderRead

order_router = APIRouter(tags=["Orders"])
cart_router=APIRouter(tags=['Cart'])
history_router=APIRouter(tags=['History'])



@cart_router.post("/cart/", response_model=CartRead, status_code=status.HTTP_201_CREATED)
def add(user_id: int, data: CartCreate, db: Session = Depends(get_db)):
    return add_to_cart(data, user_id, db)


@cart_router.patch("/cart/{product_id}/decrease", response_model=CartRead)
def decrease(user_id: int, product_id: int, db: Session = Depends(get_db)):
    return decrease_quantity(product_id, user_id, db)


@cart_router.delete("/cart/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove(user_id: int, product_id: int, db: Session = Depends(get_db)):
    return remove_from_cart(product_id, user_id, db)


@cart_router.delete("/cart/", status_code=status.HTTP_204_NO_CONTENT)
def clear(user_id: int, db: Session = Depends(get_db)):
    return clear_cart(user_id, db)


@cart_router.get("/cart/", response_model=list[CartRead])
def get(user_id: int, db: Session = Depends(get_db)):
    return get_cart(user_id, db)


@cart_router.get("/cart/total")
def total(user_id: int, db: Session = Depends(get_db)):
    return get_cart_total(user_id, db)



@order_router.post("/orders/", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create(user_id: int, db: Session = Depends(get_db)):
    return create_order(user_id, db)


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


@order_router.get("/orders/user/{user_id}")
def user_orders(user_id: int, db: Session = Depends(get_db)):
    return get_user_orders(user_id, db)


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
def cancel(order_id: int, db: Session = Depends(get_db)):
    return cancel_order(order_id, db)

from orders.views import (
    get_user_purchases, get_last_order, get_most_expensive_order,
    get_user_total_spent, get_user_orders_count,
    get_user_purchased_products, get_product_purchase_count
)


@history_router.get("/users/{user_id}/history")
def user_purchases(user_id: int, db: Session = Depends(get_db)):
    return get_user_purchases(user_id, db)


@history_router.get("/users/{user_id}/history/last")
def last_order(user_id: int, db: Session = Depends(get_db)):
    return get_last_order(user_id, db)


@history_router.get("/users/{user_id}/history/most-expensive")
def most_expensive(user_id: int, db: Session = Depends(get_db)):
    return get_most_expensive_order(user_id, db)


@history_router.get("/users/{user_id}/history/total-spent")
def total_spent(user_id: int, db: Session = Depends(get_db)):
    return get_user_total_spent(user_id, db)


@history_router.get("/users/{user_id}/history/count")
def orders_count(user_id: int, db: Session = Depends(get_db)):
    return get_user_orders_count(user_id, db)


@history_router.get("/users/{user_id}/history/products")
def purchased_products(user_id: int, db: Session = Depends(get_db)):
    return get_user_purchased_products(user_id, db)


@history_router.get("/users/{user_id}/history/products/{product_id}")
def product_purchase_count(user_id: int, product_id: int, db: Session = Depends(get_db)):
    return get_product_purchase_count(user_id, product_id, db)