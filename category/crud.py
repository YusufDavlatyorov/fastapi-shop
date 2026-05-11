from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException
from .models import Category, Product
from .schemas import CategoryCreate, ProductCreate
from orders.models import OrderItem, Order


def get_categories(
        db: Session,
        search: str | None = None,
        sort_by: str = 'id',
        order: str = 'asc'
):
    query = db.query(Category)

    if search:
        query = query.filter(Category.title.contains(search))

    column = getattr(Category, sort_by, Category.id)
    if order.lower() == 'desc':
        query = query.order_by(column.desc())
    else:
        query = query.order_by(column.asc())

    return query.all()


def get_category(db: Session, category_id: int):
    return db.query(Category).filter(Category.id == category_id).first()


def create_category(db: Session, category: CategoryCreate):
    new_category = Category(title=category.title)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


def update_category(db: Session, category: CategoryCreate, category_id: int):
    category_db = get_category(db, category_id)
    if category_db is None:
        return None

    category_db.title = category.title
    db.commit()
    db.refresh(category_db)
    return category_db


def delete_category(db: Session, category_id: int):
    category_db = get_category(db, category_id)
    if category_db is None:
        return None

    db.delete(category_db)  
    db.commit()
    return category_db


def get_products(
        db: Session,
        search: str | None = None,
        category_id: int | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        stock: int | None = None,
        sort_by: str = 'id',
        order: str = 'asc',
        skip: int = 0,
        limit: int = 10
):
    query = db.query(Product)

    if search:
        query = query.filter(Product.title.contains(search))

    if category_id:
        query = query.filter(Product.category == category_id)

    if min_price:
        query = query.filter(Product.price >= min_price)

    if max_price:
        query = query.filter(Product.price <= max_price)

    if stock:
        query = query.filter(Product.stock <= stock)

    sort_columns = {
        'id': Product.id,
        'price': Product.price,
        'title': Product.title,
        'stock': Product.stock
    }
    column = sort_columns.get(sort_by, Product.id)  

    if order == 'desc':
        query = query.order_by(column.desc())
    else:
        query = query.order_by(column.asc())

    return query.offset(skip).limit(limit).all()  


def get_product_by_category(db: Session, category_id: int):
    return db.query(Product).filter(Product.category == category_id).all()


def get_product_5(db: Session):
    return db.query(Product).filter(Product.stock <= 5).all()


def get_product_fn(db: Session):
    return db.query(Product).filter(Product.stock == 0).all()


def get_product(db: Session, product_id: int):
    return db.query(Product).filter(Product.id == product_id).first()


def create_product(db: Session, product: ProductCreate):
    category = db.get(Category, product.category)
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    new_product = Product(
        title=product.title,
        price=product.price,
        stock=product.stock,
        category=product.category
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


def update_product(db: Session, product: ProductCreate, product_id: int):
    product_db = get_product(db, product_id)
    if product_db is None:
        return None

    category = db.get(Category, product.category)
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    product_db.title = product.title
    product_db.price = product.price
    product_db.stock = product.stock
    product_db.category = product.category

    db.commit()
    db.refresh(product_db)
    return product_db


def delete_product(db: Session, product_id: int):
    product_db = get_product(db, product_id)  
    if product_db is None:
        return None

    active_order_item = db.execute(
        select(OrderItem)
        .join(Order, Order.id == OrderItem.order_id)
        .where(
            OrderItem.product_id == product_id,
            Order.status.in_(["pending"])
        )
    ).scalar_one_or_none()

    if active_order_item:
        raise HTTPException(status_code=400, detail="Нельзя удалить товар — он есть в активном заказе")

    db.delete(product_db)  
    db.commit()
    return product_db