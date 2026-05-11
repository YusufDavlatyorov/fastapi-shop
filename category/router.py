from .models import Category, Product
from .schemas import CategoryCreate, CategoryRead, ProductCreate, ProductRead
from .crud import *
from sqlalchemy.orm import Session
from database import get_db
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Literal

cat_router=APIRouter(
    prefix='/categories',
    tags=['Category']
)

product_router=APIRouter(
    prefix='/products',
    tags=['Product']
)

@cat_router.get(path='/', response_model=list[CategoryRead])
def categories(
    search:str | None=Query(None, min_length=1),
    sort_by:Literal['id', 'title']='id',
    order:Literal['asc','desc']='asc',
    db:Session=Depends(get_db)
    ):
    return get_categories(db, search, sort_by, order)

@cat_router.get(path='/{category_id}', response_model=CategoryRead)
def category(category_id:int, db:Session=Depends(get_db)):
    return get_category(db, category_id)

@cat_router.post(path='/create', response_model=CategoryCreate)
def cr_category(category:CategoryCreate, db:Session=Depends(get_db)):
    return create_category(db,category)

@cat_router.put(path='/update', response_model=CategoryCreate)
def up_category(category_id:int, category:CategoryCreate, db:Session=Depends(get_db)):
    updated= update_category(db, category_id, category)

    if updated is None:
        raise HTTPException(status_code=404, detail='category not found')
    return updated

@cat_router.delete(path='/delete')
def del_category(category_id:int, db:Session=Depends(get_db)):
    deleted=delete_category(db, category_id)

    if deleted is None:
        raise HTTPException(status_code=404, detail='category not found')
    return deleted

@product_router.get(path='/', response_model=list[ProductRead])
def products(
    search:str | None=Query(None, min_length=1),
    category:int | None=Query(None),
    min_price:float |None=Query(None),
    max_price:float |None=Query(None),
    stock:int |None=Query(None),
    sort_by:Literal['id','title','price','stock']='id',
    order:Literal['asc','desc']='asc',
    page: int =Query(None),
    page_size: int=Query(10),
    db:Session=Depends(get_db)):
    return get_products(db, search, category, min_price,max_price, stock,sort_by, order, page, page_size)

@product_router.get(path='/by_category', response_model=list[ProductRead])
def product_category(product_id:int, db:Session=Depends(get_db)):
    return get_product_by_category(db, product_id)

@product_router.get(path='/product_5', response_model=list[ProductRead])
def product_5(db:Session=Depends(get_db)):
    return get_product_5(db)

@product_router.get(path='/product_fn', response_model=list[ProductRead])
def product_fn(db:Session=Depends(get_db)):
    return get_product_fn(db)

@product_router.get(path='/{product_id}', response_model=ProductRead)
def product(product_id:int, db:Session=Depends(get_db)):
    return get_product(db, product_id)

@product_router.post(path='/create', response_model=ProductCreate)
def cr_product(product:ProductCreate, db:Session=Depends(get_db)):
    return create_product(db,product)

@product_router.put(path='/update', response_model=ProductCreate)
def up_product(product_id:int,product:ProductCreate, db:Session=Depends(get_db)):
    updated= update_product(db, product_id, product)

    if updated is None:
        raise HTTPException(status_code=404, detail='product not found')
    return updated

@product_router.delete(path='/delete')
def delete(product_id:int, db:Session=Depends(get_db)):
    deleted=delete_product(db, product_id)

    if deleted is None:
        raise HTTPException(status_code=404, detail='product not found')
    return deleted




