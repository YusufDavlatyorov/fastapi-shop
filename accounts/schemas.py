from pydantic import BaseModel, ConfigDict, model_serializer
from typing import Annotated

class UserCreate(BaseModel):
    name:str
    age:int

class UserRead(BaseModel):
    id:int
    name:str
    age:int