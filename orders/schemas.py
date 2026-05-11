from pydantic import BaseModel, ConfigDict
from datetime import datetime



class CartCreate(BaseModel):
    product_id: int
    quantity: int = 1

class CartRead(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = 1
    price_at_purchase: float

class OrderItemRead(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    price_at_purchase: float

    model_config = ConfigDict(from_attributes=True)



class OrderCreate(BaseModel):
    total_price: float = 0.0
    status: str = "pending"

class OrderRead(BaseModel):
    id: int
    user_id: int
    total_price: float
    status: str
    created_at: datetime
    items: list[OrderItemRead] = []

    model_config = ConfigDict(from_attributes=True)