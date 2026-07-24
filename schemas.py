# imports
from pydantic import BaseModel

from datetime import datetime
from typing import Optional


# Schema for incoming property features
class PropertyBase(BaseModel):
    house_id: int
    area_sqft: int
    bedrooms: int
    bathrooms: int
    floors: int
    age_years: int
    garage: int
    location: str
    distance_city_km: int
    school_rating: float
    crime_rate: int
    actual_house_price: float

    class Config:
        from_attributes = True


# Schema for returning prediction results
class PredictionResponse(BaseModel):
    prediction_id: int
    house_id: int
    predicted_price: float
    prediction_error: float

    class Config:
        from_attributes = True
