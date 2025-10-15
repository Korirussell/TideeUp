"""
Geo Service - Geo-spatial distance calculations and dorm sorting
"""
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import math
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import DistanceResult, GeoLocation
from shared.models_db import Dorm as DormDB, User as UserDB, SalesProduct as SalesProductDB
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Geo Service",
    description="Geo-spatial distance calculations and dorm sorting",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "geo"}


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula"""
    R = 3959  # Earth's radius in miles
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c


def get_distance_label(distance_miles: float) -> str:
    """Get human-readable distance label"""
    if distance_miles == 0:
        return "Your Building"
    elif distance_miles < 0.1:
        return "Next Door"
    elif distance_miles < 0.5:
        return "Very Close"
    elif distance_miles < 1.0:
        return "Close"
    elif distance_miles < 2.0:
        return "Nearby"
    else:
        return "Far"


def estimate_walk_time(distance_miles: float) -> int:
    """Estimate walking time in minutes (assuming 3 mph average)"""
    return int((distance_miles / 3.0) * 60)


@app.post("/distance", response_model=DistanceResult)
async def calculate_distance_between_points(
    point1: GeoLocation,
    point2: GeoLocation
):
    """Calculate distance between two geographic points"""
    
    distance_miles = calculate_distance(
        point1.latitude, point1.longitude,
        point2.latitude, point2.longitude
    )
    
    distance_label = get_distance_label(distance_miles)
    walk_time = estimate_walk_time(distance_miles)
    
    return DistanceResult(
        distance_miles=distance_miles,
        distance_label=distance_label,
        walk_time_minutes=walk_time
    )


@app.get("/distance/dorm/{dorm1_id}/dorm/{dorm2_id}", response_model=DistanceResult)
async def calculate_dorm_distance(
    dorm1_id: int,
    dorm2_id: int,
    db: Session = Depends(get_db)
):
    """Calculate distance between two dorms"""
    
    dorm1 = db.query(DormDB).filter(DormDB.id == dorm1_id).first()
    dorm2 = db.query(DormDB).filter(DormDB.id == dorm2_id).first()
    
    if not dorm1 or not dorm2:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or both dorms not found"
        )
    
    distance_miles = calculate_distance(
        dorm1.latitude, dorm1.longitude,
        dorm2.latitude, dorm2.longitude
    )
    
    distance_label = get_distance_label(distance_miles)
    walk_time = estimate_walk_time(distance_miles)
    
    return DistanceResult(
        distance_miles=distance_miles,
        distance_label=distance_label,
        walk_time_minutes=walk_time
    )


@app.get("/products/nearby", response_model=List[dict])
async def get_products_nearby(
    user_dorm_id: int,
    max_distance_miles: Optional[float] = None,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Get products sorted by distance from user's dorm"""
    
    # Get user's dorm
    user_dorm = db.query(DormDB).filter(DormDB.id == user_dorm_id).first()
    if not user_dorm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User dorm not found"
        )
    
    # Get all active products
    products = db.query(SalesProductDB).filter(SalesProductDB.status == "active").all()
    
    # Calculate distances and sort
    product_distances = []
    for product in products:
        # Get product's dorm
        product_dorm = db.query(DormDB).filter(DormDB.id == product.dorm_id).first()
        if not product_dorm:
            continue
        
        # Calculate distance
        distance_miles = calculate_distance(
            user_dorm.latitude, user_dorm.longitude,
            product_dorm.latitude, product_dorm.longitude
        )
        
        # Apply distance filter if specified
        if max_distance_miles and distance_miles > max_distance_miles:
            continue
        
        product_distances.append({
            "product": product,
            "distance_miles": distance_miles,
            "distance_label": get_distance_label(distance_miles),
            "walk_time_minutes": estimate_walk_time(distance_miles)
        })
    
    # Sort by distance
    product_distances.sort(key=lambda x: x["distance_miles"])
    
    # Limit results
    product_distances = product_distances[:limit]
    
    # Format response
    result = []
    for item in product_distances:
        product_dict = item["product"].__dict__.copy()
        product_dict["distance_miles"] = item["distance_miles"]
        product_dict["distance_label"] = item["distance_label"]
        product_dict["walk_time_minutes"] = item["walk_time_minutes"]
        result.append(product_dict)
    
    return result


@app.get("/dorms/nearby/{dorm_id}", response_model=List[dict])
async def get_nearby_dorms(
    dorm_id: int,
    max_distance_miles: float = 2.0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get dorms near a specific dorm"""
    
    # Get reference dorm
    reference_dorm = db.query(DormDB).filter(DormDB.id == dorm_id).first()
    if not reference_dorm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reference dorm not found"
        )
    
    # Get all other dorms
    other_dorms = db.query(DormDB).filter(DormDB.id != dorm_id).all()
    
    # Calculate distances
    dorm_distances = []
    for dorm in other_dorms:
        distance_miles = calculate_distance(
            reference_dorm.latitude, reference_dorm.longitude,
            dorm.latitude, dorm.longitude
        )
        
        if distance_miles <= max_distance_miles:
            dorm_distances.append({
                "dorm": dorm,
                "distance_miles": distance_miles,
                "distance_label": get_distance_label(distance_miles),
                "walk_time_minutes": estimate_walk_time(distance_miles)
            })
    
    # Sort by distance
    dorm_distances.sort(key=lambda x: x["distance_miles"])
    
    # Limit results
    dorm_distances = dorm_distances[:limit]
    
    # Format response
    result = []
    for item in dorm_distances:
        dorm_dict = item["dorm"].__dict__.copy()
        dorm_dict["distance_miles"] = item["distance_miles"]
        dorm_dict["distance_label"] = item["distance_label"]
        dorm_dict["walk_time_minutes"] = item["walk_time_minutes"]
        result.append(dorm_dict)
    
    return result


@app.get("/dorms/{dorm_id}/stats")
async def get_dorm_geo_stats(
    dorm_id: int,
    db: Session = Depends(get_db)
):
    """Get geographic statistics for a dorm"""
    
    dorm = db.query(DormDB).filter(DormDB.id == dorm_id).first()
    if not dorm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dorm not found"
        )
    
    # Get all other dorms
    other_dorms = db.query(DormDB).filter(DormDB.id != dorm_id).all()
    
    # Calculate distances to all other dorms
    distances = []
    for other_dorm in other_dorms:
        distance = calculate_distance(
            dorm.latitude, dorm.longitude,
            other_dorm.latitude, other_dorm.longitude
        )
        distances.append(distance)
    
    # Calculate statistics
    if distances:
        min_distance = min(distances)
        max_distance = max(distances)
        avg_distance = sum(distances) / len(distances)
        
        # Find closest and farthest dorms
        closest_dorm = None
        farthest_dorm = None
        
        for other_dorm in other_dorms:
            distance = calculate_distance(
                dorm.latitude, dorm.longitude,
                other_dorm.latitude, other_dorm.longitude
            )
            if distance == min_distance:
                closest_dorm = other_dorm
            if distance == max_distance:
                farthest_dorm = other_dorm
    else:
        min_distance = max_distance = avg_distance = 0
        closest_dorm = farthest_dorm = None
    
    return {
        "dorm_id": dorm_id,
        "dorm_name": dorm.name,
        "coordinates": {
            "latitude": dorm.latitude,
            "longitude": dorm.longitude
        },
        "distance_stats": {
            "min_distance_miles": min_distance,
            "max_distance_miles": max_distance,
            "avg_distance_miles": avg_distance,
            "total_dorms": len(other_dorms)
        },
        "closest_dorm": {
            "id": closest_dorm.id,
            "name": closest_dorm.name,
            "distance_miles": min_distance
        } if closest_dorm else None,
        "farthest_dorm": {
            "id": farthest_dorm.id,
            "name": farthest_dorm.name,
            "distance_miles": max_distance
        } if farthest_dorm else None
    }


@app.get("/dorms")
async def get_all_dorms(db: Session = Depends(get_db)):
    """Get all dorms with their coordinates"""
    
    dorms = db.query(DormDB).all()
    result = []
    
    for dorm in dorms:
        result.append({
            "id": dorm.id,
            "name": dorm.name,
            "latitude": dorm.latitude,
            "longitude": dorm.longitude,
            "university_id": dorm.university_id
        })
    
    return result


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
