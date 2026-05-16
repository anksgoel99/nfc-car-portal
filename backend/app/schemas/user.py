from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    name: str
    phone: str
    car_number: str
    pin: str = Field(..., min_length=4, max_length=4, pattern="^[0-9]{4}$")  # ✅ New field with 4-digit validation

class UserOut(BaseModel):
    id: int
    name: str
    phone: str
    car_number: str

    class Config:
        orm_mode = True

