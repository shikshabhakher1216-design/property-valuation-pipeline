# imports

from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime

from sqlalchemy.orm import relationship

import datetime

from database import Base


# 1. PROPERTY DETAILS TABLE (Parent)
# ==========================================
class Property(Base):
    __tablename__ = "properties"

    # Primary key tracking unique house assets
    house_id = Column(Integer, primary_key=True, index=True)
    
    # Structural details
    area_sqft = Column(Integer, nullable=False)
    bedrooms = Column(Integer, nullable=False)
    bathrooms = Column(Integer, nullable=False)
    floors = Column(Integer, nullable=False)
    age_years = Column(Integer, nullable=False)
    garage = Column(Integer, nullable=False)

    # Location and environmental parameters
    location = Column(String(50), nullable=False)
    distance_city_km = Column(Integer, nullable=False)
    school_rating = Column(Float, nullable=True)
    crime_rate = Column(Integer, nullable=False)
    
    # Target target/valuation metric
    actual_house_price = Column(Float, nullable=False)

    # Relationship linking down to its individual price calculation
    prediction = relationship("Prediction", uselist=False, back_populates="property", cascade="all, delete-orphan")


# ==========================================
# 2. PREDICTED PRICES TABLE (Child)
# ==========================================
class Prediction(Base):
    __tablename__ = "predictions"

    prediction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Relational link: One property can only have one active prediction outcome mapping
    house_id = Column(Integer, ForeignKey("properties.house_id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Core valuation engine results
    predicted_price = Column(Float, nullable=False)
    prediction_error = Column(Float, nullable=True)

    # Two-way structural mapping relationships
    property = relationship("Property", back_populates="prediction")
    history_logs = relationship("PredictionHistory", back_populates="prediction", cascade="all, delete-orphan")


# ==========================================
# 3. PREDICTION HISTORY TABLE (Grandchild Log)
# ==========================================
class PredictionHistory(Base):
    __tablename__ = "prediction_history"

    history_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    
    # Relational link: Tracks logging timeline back to a specific prediction execution
    prediction_id = Column(Integer, ForeignKey("predictions.prediction_id", ondelete="CASCADE"), nullable=False)
    
    # Automatically stamps system date & time upon log file creation
    prediction_date = Column(DateTime, default=datetime.datetime.utcnow, nullable=False)

    # Reverse mapping route relationship
    prediction = relationship("Prediction", back_populates="history_logs")




