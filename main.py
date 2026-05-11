from fastapi import FastAPI
from database import Base, engine
from accounts.models import User
from category.models import Category, Product
from orders.models import Cart, Order, OrderItem
from review.models import Review, Favourite


Base.metadata.create_all(bind=engine)

app = FastAPI()

from accounts.router import u_router
from category.router import cat_router, product_router
from orders.router import cart_router,order_router,history_router
from review.router import router as review_router


app.include_router(u_router)
app.include_router(cat_router)
app.include_router(product_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(history_router)
app.include_router(review_router)