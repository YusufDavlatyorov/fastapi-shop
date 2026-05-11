from sqlalchemy.orm import Session
from sqlalchemy import select, func
from fastapi import HTTPException
from review.models import Review, Favourite
from review.schemas import ReviewCreate, FavouriteCreate
from category.models import Product


def add_review(user_id: int, data: ReviewCreate, db: Session):
    product = db.get(Product, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    existing = db.execute(
        select(Review).where(Review.user_id == user_id, Review.product_id == data.product_id)
    ).scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Вы уже оставили отзыв на этот товар")

    review = Review(
        user_id=user_id,
        product_id=data.product_id,
        text=data.text,
        rating=data.rating
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def get_product_reviews(product_id: int, db: Session):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    reviews = db.execute(
        select(Review).where(Review.product_id == product_id)
    ).scalars().all()

    return reviews


def delete_review(review_id: int, user_id: int, db: Session):
    review = db.get(Review, review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")

    if review.user_id != user_id:
        raise HTTPException(status_code=403, detail="Нет доступа")

    db.delete(review)
    db.commit()


def get_product_avg_rating(product_id: int, db: Session):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    result = db.execute(
        select(func.avg(Review.rating)).where(Review.product_id == product_id)
    ).scalar()

    avg = round(result, 2) if result else 0.0
    return {"product_id": product_id, "avg_rating": avg}


def get_top_rated_products(db: Session, min_rating: float = 4.0):
    rows = db.execute(
        select(Review.product_id, func.avg(Review.rating).label('avg_rating'))
        .group_by(Review.product_id)
        .having(func.avg(Review.rating) >= min_rating)
        .order_by(func.avg(Review.rating).desc())
    ).all()

    result = []
    for row in rows:
        product = db.get(Product, row.product_id)
        result.append({
            "product_id": row.product_id,
            "title": product.title if product else "Товар удалён",
            "avg_rating": round(row.avg_rating, 2)
        })

    return result


def get_low_rated_products(db: Session, max_rating: float = 2.0):
    rows = db.execute(
        select(Review.product_id, func.avg(Review.rating).label('avg_rating'))
        .group_by(Review.product_id)
        .having(func.avg(Review.rating) <= max_rating)
        .order_by(func.avg(Review.rating).asc())
    ).all()

    result = []
    for row in rows:
        product = db.get(Product, row.product_id)
        result.append({
            "product_id": row.product_id,
            "title": product.title if product else "Товар удалён",
            "avg_rating": round(row.avg_rating, 2)
        })

    return result


def add_to_favourites(user_id: int, data: FavouriteCreate, db: Session):
    product = db.get(Product, data.product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    existing = db.execute(
        select(Favourite).where(Favourite.user_id == user_id, Favourite.product_id == data.product_id)
    ).scalar_one_or_none()

    if existing:
        raise HTTPException(status_code=400, detail="Товар уже в избранном")

    fav = Favourite(user_id=user_id, product_id=data.product_id)
    db.add(fav)
    db.commit()
    db.refresh(fav)
    return fav


def remove_from_favourites(user_id: int, product_id: int, db: Session):
    fav = db.execute(
        select(Favourite).where(Favourite.user_id == user_id, Favourite.product_id == product_id)
    ).scalar_one_or_none()

    if not fav:
        raise HTTPException(status_code=404, detail="Товар не найден в избранном")

    db.delete(fav)
    db.commit()


def get_user_favourites(user_id: int, db: Session):
    favs = db.execute(
        select(Favourite).where(Favourite.user_id == user_id)
    ).scalars().all()

    result = []
    for fav in favs:
        product = db.get(Product, fav.product_id)
        result.append({
            "favourite_id": fav.id,
            "product_id": fav.product_id,
            "title": product.title if product else "Товар удалён",
            "price": product.price if product else None,
            "created_at": fav.created_at
        })

    return result


def check_in_favourites(user_id: int, product_id: int, db: Session):
    fav = db.execute(
        select(Favourite).where(Favourite.user_id == user_id, Favourite.product_id == product_id)
    ).scalar_one_or_none()

    return {"product_id": product_id, "in_favourites": fav is not None}