from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CarBase(BaseModel):
    make: str
    model: str
    year: int
    price: float
    color: Optional[str] = None
    url: str

class CarCreate(CarBase):
    pass

class CarInDBBase(CarBase):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True

class Car(CarInDBBase):
    pass

class PaginatedCars(BaseModel):
    total: int
    items: list[Car]
    page: int
    size: int
