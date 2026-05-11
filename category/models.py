from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey,Float
from orders.models import Cart

class Category(Base):
    __tablename__='category'
    id:Mapped[int]=mapped_column(primary_key=True, index=True)
    title:Mapped[str]=mapped_column(String)
    products: Mapped[list["Product"]] = relationship(back_populates="category_rel")

class Product(Base):
    __tablename__='products'
    id:Mapped[int]=mapped_column(primary_key=True, index=True)
    title:Mapped[str]=mapped_column(String)
    price:Mapped[float]=mapped_column(Float)
    stock:Mapped[int]=mapped_column(Integer)
    category:Mapped[int]=mapped_column(ForeignKey('category.id', ondelete='CASCADE', onupdate='CASCADE'))
    category_rel: Mapped["Category"] = relationship(back_populates="products")
