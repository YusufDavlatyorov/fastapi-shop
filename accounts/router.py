from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from .models import User
from .schemas import UserCreate, UserRead, LoginSchema, TokenSchema
from .crud import (
    get_users, get_user, create_user, login_user, delete_user,
    get_purchase_history, get_user_stats, get_total_spent, get_user_cart
)
from .auth import get_current_user

u_router = APIRouter(prefix='/users', tags=['Users'])


@u_router.post('/register', response_model=UserRead)
def register(user: UserCreate, db: Session = Depends(get_db)):
    return create_user(db, user)


@u_router.post('/login', response_model=TokenSchema)
def login(data: LoginSchema, db: Session = Depends(get_db)):
    return login_user(db, data.username, data.password)


@u_router.get('/me', response_model=UserRead)
def me(current_user: User = Depends(get_current_user)):
    return current_user


@u_router.get('/', response_model=list[UserRead])
def users(db: Session = Depends(get_db)):
    return get_users(db)


@u_router.get('/{user_id}', response_model=UserRead)
def user(user_id: int, db: Session = Depends(get_db)):
    return get_user(db, user_id)


@u_router.delete('/delete')
def del_user(user_id: int, db: Session = Depends(get_db)):
    deleted = delete_user(db, user_id)
    if deleted is None:
        raise HTTPException(status_code=404, detail='User not found')
    return deleted


@u_router.get('/{user_id}/history')
def purchase_history(user_id: int, db: Session = Depends(get_db)):
    return get_purchase_history(user_id, db)


@u_router.get('/{user_id}/stats')
def user_stats(user_id: int, db: Session = Depends(get_db)):
    return get_user_stats(user_id, db)


@u_router.get('/{user_id}/total-spent')
def total_spent(user_id: int, db: Session = Depends(get_db)):
    return get_total_spent(user_id, db)


@u_router.get('/{user_id}/cart')
def user_cart(user_id: int, db: Session = Depends(get_db)):
    return get_user_cart(user_id, db)