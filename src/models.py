from pydantic import BaseModel

class Item(BaseModel):
    hs_code: str
    description: str
    unit_price: float
    quantity: int
    origin: str = "CN"

class Assumptions(BaseModel):
    freight_flat: float = 1200.0
    insurance_rate: float = 0.005

class Tariff(BaseModel):
    hs_code: str
    ad_valorem: float 