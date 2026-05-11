from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String
from database import Base
from orders.models import Order

class User(Base):
    __tablename__='users'
    id:Mapped[int]=mapped_column(primary_key=True, index=True)
    name:Mapped[str]=mapped_column(String)
    age:Mapped[int]=mapped_column(Integer)

