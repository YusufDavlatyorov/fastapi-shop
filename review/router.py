from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from review.schemas import ReviewCreate, ReviewRead, FavouriteCreate, FavouriteRead
from review.views import (
    add_review, get_product_reviews, delete_review,
    get_product_avg_rating, get_top_rated_products, get_low_rated_products,
    add_to_favourites, remove_from_favourites,
    get_user_favourites, check_in_favourites
)

router = APIRouter(tags=["Reviews and Favourites"])


@router.post("/reviews/", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(user_id: int, data: ReviewCreate, db: Session = Depends(get_db)):
    return add_review(user_id, data, db)


@router.get("/reviews/products/{product_id}", response_model=list[ReviewRead])
def product_reviews(product_id: int, db: Session = Depends(get_db)):
    return get_product_reviews(product_id, db)


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_review(review_id: int, user_id: int, db: Session = Depends(get_db)):
    return delete_review(review_id, user_id, db)


@router.get("/reviews/products/{product_id}/rating")
def avg_rating(product_id: int, db: Session = Depends(get_db)):
    return get_product_avg_rating(product_id, db)


@router.get("/reviews/top-rated")
def top_rated(min_rating: float = 4.0, db: Session = Depends(get_db)):
    return get_top_rated_products(db, min_rating)


@router.get("/reviews/low-rated")
def low_rated(max_rating: float = 2.0, db: Session = Depends(get_db)):
    return get_low_rated_products(db, max_rating)



@router.post("/favourites/", response_model=FavouriteRead, status_code=status.HTTP_201_CREATED)
def add_favourite(user_id: int, data: FavouriteCreate, db: Session = Depends(get_db)):
    return add_to_favourites(user_id, data, db)


@router.delete("/favourites/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favourite(user_id: int, product_id: int, db: Session = Depends(get_db)):
    return remove_from_favourites(user_id, product_id, db)


@router.get("/favourites/")
def user_favourites(user_id: int, db: Session = Depends(get_db)):
    return get_user_favourites(user_id, db)


@router.get("/favourites/check")
def check_favourite(user_id: int, product_id: int, db: Session = Depends(get_db)):
    return check_in_favourites(user_id, product_id, db)