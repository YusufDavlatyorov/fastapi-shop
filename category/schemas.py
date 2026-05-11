from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated

class CategoryCreate(BaseModel):
    title:str

class CategoryRead(BaseModel):
    id:int
    title:str
    model_config=ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    title:str
    price:Annotated[float, Field(gt=0)]
    stock:Annotated[int, Field(gt=0)]
    category:int

class ProductRead(BaseModel):
    id:int
    title:str
    price:float
    stock:int
    category:int
    model_config=ConfigDict(from_attributes=True)
