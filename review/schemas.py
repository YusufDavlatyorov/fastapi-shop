from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime

class ReviewCreate(BaseModel):
    product_id: int
    text: str
    rating: int

    @field_validator('rating')
    @classmethod
    def rating_must_be_valid(cls, v):
        if v < 1 or v > 5:
            raise ValueError('Rating должен быть от 1 до 5')
        return v

class ReviewRead(BaseModel):
    id: int
    user_id: int
    product_id: int
    text: str
    rating: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)



class FavouriteCreate(BaseModel):
    product_id: int


class FavouriteRead(BaseModel):
    id: int
    user_id: int
    product_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)