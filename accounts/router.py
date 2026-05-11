from fastapi import APIRouter, HTTPException, Depends
from .models import User
from .schemas import UserCreate, UserRead
from .crud import *
from sqlalchemy.orm import Session
from database import get_db

u_router=APIRouter(
    prefix='/users',
    tags=['Users']
)
@u_router.get(path='/', response_model=list[UserRead])
def users(db:Session=Depends(get_db)):
    return get_users(db)

@u_router.get(path='/{user_id}', response_model=UserRead)
def user(user_id:int, db:Session=Depends(get_db)):
    return get_user(db, user_id)

@u_router.post('/create', response_model=UserCreate)
def cr_user(user:UserCreate, db:Session=Depends(get_db)):
    return create_user(db,user)

@u_router.put('/update', response_model=UserCreate)
def up_user(user:UserCreate,user_id:int, db:Session=Depends(get_db)):
    updated_user=update_user(db,user,user_id)

    if updated_user is None:
        raise HTTPException(status_code=404, detail='User not found')
    return updated_user

@u_router.delete('/delete')
def del_user(user_id:int, db:Session=Depends(get_db)):
    deleted_user= delete_user(db,user_id)

    if deleted_user is None:
        raise HTTPException(status_code=404, detail='User not found')
    return deleted_user



@u_router.get("/users/{user_id}/history")
def purchase_history(user_id: int, db: Session = Depends(get_db)):
    return get_purchase_history(user_id, db)


@u_router.get("/users/{user_id}/stats")
def user_stats(user_id: int, db: Session = Depends(get_db)):
    return get_user_stats(user_id, db)


@u_router.get("/users/{user_id}/total-spent")
def total_spent(user_id: int, db: Session = Depends(get_db)):
    return get_total_spent(user_id, db)


@u_router.get("/users/{user_id}/cart")
def user_cart(user_id: int, db: Session = Depends(get_db)):
    return get_user_cart(user_id, db)