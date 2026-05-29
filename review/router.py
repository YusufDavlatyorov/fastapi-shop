from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db
from accounts.models import User
from accounts.auth import get_current_user
from review.schemas import ReviewCreate, ReviewRead, FavouriteCreate, FavouriteRead
from review.views import (
    add_review, get_product_reviews, delete_review,
    get_product_avg_rating, get_top_rated_products, get_low_rated_products,
    add_to_favourites, remove_from_favourites,
    get_user_favourites, check_in_favourites
)

router = APIRouter(tags=["Reviews and Favourites"])



@router.post("/reviews/", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
def create_review(data: ReviewCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return add_review(current_user.id, data, db)


@router.get("/reviews/products/{product_id}", response_model=list[ReviewRead])
def product_reviews(product_id: int, db: Session = Depends(get_db)):
    return get_product_reviews(product_id, db)


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_review(review_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return delete_review(review_id, current_user.id, db)


@router.get("/reviews/top-rated")
def top_rated(min_rating: float = 4.0, db: Session = Depends(get_db)):
    return get_top_rated_products(db, min_rating)


@router.get("/reviews/low-rated")
def low_rated(max_rating: float = 2.0, db: Session = Depends(get_db)):
    return get_low_rated_products(db, max_rating)


@router.get("/reviews/products/{product_id}/rating")
def avg_rating(product_id: int, db: Session = Depends(get_db)):
    return get_product_avg_rating(product_id, db)



@router.post("/favourites/", response_model=FavouriteRead, status_code=status.HTTP_201_CREATED)
def add_favourite(data: FavouriteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return add_to_favourites(current_user.id, data, db)


@router.delete("/favourites/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_favourite(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return remove_from_favourites(current_user.id, product_id, db)


@router.get("/favourites/")
def user_favourites(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return get_user_favourites(current_user.id, db)


@router.get("/favourites/check")
def check_favourite(product_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return check_in_favourites(current_user.id, product_id, db)