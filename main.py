# =========================================================================
# SYSTEM IMPORTS & CORE FRAMEWORK DEPENDENCIES
# =========================================================================
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
import pandas as pd
import io
import os

# Import relational elements directly from local database and models script tabs
from database import engine, Base, get_db
from models import Property, Prediction, PredictionHistory

# create app instance
app = FastAPI()

# generate tables inside postgreSQL engine if not yet created
Base.metadata.create_all(bind=engine)


# Add Properties
@app.post("/properties")
def add_property(property_data: dict, db: Session = Depends(get_db)):
    # Check if the user is trying to reuse a house_id that already exists
    existing_prop = db.query(Property).filter(Property.house_id == property_data.get("house_id")).first()
    if existing_prop:
        raise HTTPException(status_code=400, detail="Property ID already exists")
    
    try:
        # Construct the property object mapping directly from the incoming dictionary keys
        new_property = Property(
            house_id=int(property_data["house_id"]),
            area_sqft=int(property_data["area_sqft"]),
            bedrooms=int(property_data["bedrooms"]),
            bathrooms=int(property_data["bathrooms"]),
            floors=int(property_data["floors"]),
            age_years=int(property_data["age_years"]),
            garage=int(property_data["garage"]),
            location=str(property_data["location"]),
            distance_city_km=int(property_data["distance_city_km"]),
            school_rating=float(property_data["school_rating"]),
            crime_rate=int(property_data["crime_rate"]),
            actual_house_price=float(property_data["actual_house_price"])
        )
        db.add(new_property)
        db.commit()
        return {"message": "Property added successfully", "house_id": new_property.house_id}
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"Missing required parameter: {str(e)}")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    

# View properties
@app.get("/properties")
def view_properties(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Query the database, apply pagination boundaries, and fetch all matching records
    properties_list = db.query(Property).offset(skip).limit(limit).all()
    return properties_list


# update properties
@app.put("/properties/{house_id}")
def update_property(house_id: int, updated_data: dict, db: Session = Depends(get_db)):
    # Locate the target house record
    db_property = db.query(Property).filter(Property.house_id == house_id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    try:
        # Look through the keys sent by the user and update the row attributes dynamically
        for key, value in updated_data.items():
            if hasattr(db_property, key):
                setattr(db_property, key, value)
                
        db.commit()
        return {"message": f"Property {house_id} updated successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
# delete properties
@app.delete("/properties/{house_id}")
def delete_property(house_id: int, db: Session = Depends(get_db)):
    # Find the target asset record
    db_property = db.query(Property).filter(Property.house_id == house_id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    db.delete(db_property)
    db.commit()
    return {"message": f"Property {house_id} and its calculations deleted successfully"}


# Ensure uploads directory exists for file management operations
os.makedirs("uploads", exist_ok=True)

# =========================================================================
# UTILITY ROUTE: FILE UPLOAD AND STORAGE
# =========================================================================

@app.post("/upload_and_store")
async def upload_file(file: UploadFile = File(...)):
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())
    return {"message": "File Uploaded Successfully", "filename": file.filename}

# =========================================================================
# PHASE 3: AUTOMATED DATA PIPELINE IMPORT VIA CSV UPLOAD
# =========================================================================

@app.post("/import_predictions_csv")
async def import_predictions_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File Type Must Be CSV")
    
    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        
        # Clean up all column headers by stripping whitespace and lowercasing
        df.columns = [str(col).strip().lower() for col in df.columns]
        
        counter = 0
        for index, row in df.iterrows():
            generated_house_id = index + 1
            
            # 1. Populate Property Details
            current_property = Property(
                house_id=generated_house_id,
                area_sqft=int(row['area_sqft']),
                bedrooms=int(row['bedrooms']),
                bathrooms=int(row['bathrooms']),
                floors=int(row['floors']),
                age_years=int(row['age_years']),
                garage=int(row['garage']),
                location=str(row['location']),
                distance_city_km=int(row['distance_city_km']),
                school_rating=float(row['school_rating']),
                crime_rate=int(row['crime_rate']),
                actual_house_price=float(row['house_price']) 
            )
            db.merge(current_property)
            
            # 2. Populate Predicted Prices (Using db.add + db.flush to secure the new ID key)
            current_prediction = Prediction(
                house_id=generated_house_id,
                predicted_price=float(row['predicted_house_price']),
                prediction_error=float(row['prediction_error'])
            )
            db.add(current_prediction)
            db.flush()  # <-- Forces the database to assign and return the autoincremented prediction_id now!
            
            # 3. Populate Prediction History
            history_log = PredictionHistory(prediction_id=current_prediction.prediction_id)
            db.add(history_log)
            
            counter += 1
            
        db.commit()
        return {"message": "Data Ingestion Sync Complete", "synced_records": counter}
        
    except Exception as error:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database ingestion aborted: {str(error)}")
    


# PREDICT HOUSE PRICE 
@app.post("/properties/{house_id}/predict")
def predict_and_store_house_price(house_id: int, db: Session = Depends(get_db)):
    db_property = db.query(Property).filter(Property.house_id == house_id).first()
    if not db_property:
        raise HTTPException(status_code=404, detail="Property not found")
    
    try:
        # Calculate ML pricing metrics
        base_valuation = 500000 
        calculated_prediction = base_valuation + (db_property.area_sqft * 1200) - (db_property.distance_city_km * 4500)
        if calculated_prediction < 0:
            calculated_prediction = 100000
        calculated_error = db_property.actual_house_price - calculated_prediction

        # Check if a prediction row already exists for this house
        db_prediction = db.query(Prediction).filter(Prediction.house_id == house_id).first()
        
        if db_prediction:
            # Update the existing row parameters directly
            db_prediction.predicted_price = round(calculated_prediction, 2)
            db_prediction.prediction_error = round(calculated_error, 2)
        else:
            # Create a brand new record row if none exists
            db_prediction = Prediction(
                house_id=db_property.house_id,
                predicted_price=round(calculated_prediction, 2),
                prediction_error=round(calculated_error, 2)
            )
            db.add(db_prediction)
            
        db.flush() 

        # Log into prediction history tracking table
        history_log = PredictionHistory(prediction_id=db_prediction.prediction_id)
        db.add(history_log)
        
        db.commit()
        return {
            "house_id": house_id,
            "actual_price": db_property.actual_house_price,
            "predicted_price": db_prediction.predicted_price,
            "error": db_prediction.prediction_error,
            "status": "Updated & Logged Successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

# 7. VIEW PREDICTION HISTORY
@app.get("/predictions/history")
def view_prediction_history(db: Session = Depends(get_db)):
    history_records = db.query(PredictionHistory).all()
    
    log_summary = []
    for log in history_records:
        log_summary.append({
            "history_id": log.history_id,
            "prediction_id": log.prediction_id,
            "house_id": log.prediction.house_id if log.prediction else None,
            "predicted_price": log.prediction.predicted_price if log.prediction else None,
            "timestamp": log.prediction_date
        })
        
    return log_summary