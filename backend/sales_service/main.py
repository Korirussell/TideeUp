"""
Sales Service - Marketplace functionality for buying and selling
"""
from fastapi import FastAPI, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import (
    SalesProduct, SalesProductCreate, SalesProductWithDistance,
    ProductSearchFilters, PaginatedResponse
)
from shared.models_db import SalesProduct as SalesProductDB, User as UserDB, Dorm as DormDB
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Sales Service",
    description="Sales marketplace functionality",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "sales"}


@app.post("/products", response_model=SalesProduct)
async def create_product(
    product_data: SalesProductCreate,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new product listing"""
    
    # Get user's dorm
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create product
    db_product = SalesProductDB(
        seller_id=current_user.user_id,
        dorm_id=user.dorm_id,
        title=product_data.title,
        description=product_data.description,
        price=product_data.price,
        category=product_data.category,
        condition=product_data.condition,
        image_url=product_data.image_url,
        preferred_meeting_location=product_data.preferred_meeting_location
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@app.get("/products", response_model=List[SalesProductWithDistance])
async def get_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    condition: Optional[str] = None,
    max_distance_miles: Optional[float] = None,
    dorm_id: Optional[int] = None,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get products with filtering and pagination"""
    
    # Get user's dorm for distance calculations
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build query
    query = db.query(SalesProductDB).filter(SalesProductDB.status == "active")
    
    # Apply filters
    if category:
        query = query.filter(SalesProductDB.category == category)
    if min_price is not None:
        query = query.filter(SalesProductDB.price >= min_price)
    if max_price is not None:
        query = query.filter(SalesProductDB.price <= max_price)
    if condition:
        query = query.filter(SalesProductDB.condition == condition)
    if dorm_id:
        query = query.filter(SalesProductDB.dorm_id == dorm_id)
    
    # Pagination
    offset = (page - 1) * per_page
    products = query.offset(offset).limit(per_page).all()
    
    # Add distance information (simplified for MVP)
    result = []
    for product in products:
        product_dict = product.__dict__.copy()
        
        # Get seller and dorm info
        seller = db.query(UserDB).filter(UserDB.id == product.seller_id).first()
        dorm = db.query(DormDB).filter(DormDB.id == product.dorm_id).first()
        
        product_dict["seller_name"] = seller.name if seller else None
        product_dict["seller_dorm"] = dorm.name if dorm else None
        
        # Calculate distance (simplified - in real implementation, use PostGIS)
        if user.dorm_id == product.dorm_id:
            product_dict["distance_miles"] = 0.0
            product_dict["distance_label"] = "Your Building"
        else:
            # For MVP, just show "Other Dorms"
            product_dict["distance_miles"] = None
            product_dict["distance_label"] = "Other Dorms"
        
        result.append(SalesProductWithDistance(**product_dict))
    
    return result


@app.get("/products/{product_id}", response_model=SalesProductWithDistance)
async def get_product(
    product_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific product by ID"""
    
    product = db.query(SalesProductDB).filter(SalesProductDB.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get seller and dorm info
    seller = db.query(UserDB).filter(UserDB.id == product.seller_id).first()
    dorm = db.query(DormDB).filter(DormDB.id == product.dorm_id).first()
    
    product_dict = product.__dict__.copy()
    product_dict["seller_name"] = seller.name if seller else None
    product_dict["seller_dorm"] = dorm.name if dorm else None
    
    # Get user's dorm for distance calculation
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if user and user.dorm_id == product.dorm_id:
        product_dict["distance_miles"] = 0.0
        product_dict["distance_label"] = "Your Building"
    else:
        product_dict["distance_miles"] = None
        product_dict["distance_label"] = "Other Dorms"
    
    return SalesProductWithDistance(**product_dict)


@app.put("/products/{product_id}", response_model=SalesProduct)
async def update_product(
    product_id: int,
    product_update: dict,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a product listing"""
    
    product = db.query(SalesProductDB).filter(SalesProductDB.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Only seller can update their product
    if product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Update allowed fields
    allowed_fields = ["title", "description", "price", "category", "condition", 
                     "image_url", "preferred_meeting_location", "status"]
    for field, value in product_update.items():
        if field in allowed_fields and hasattr(product, field):
            setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    
    return product


@app.delete("/products/{product_id}")
async def delete_product(
    product_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a product listing"""
    
    product = db.query(SalesProductDB).filter(SalesProductDB.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Only seller can delete their product
    if product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(product)
    db.commit()
    
    return {"message": "Product deleted successfully"}


@app.get("/products/user/{user_id}", response_model=List[SalesProduct])
async def get_user_products(
    user_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all products by a specific user"""
    
    products = db.query(SalesProductDB).filter(SalesProductDB.seller_id == user_id).all()
    return products


@app.get("/products/my", response_model=List[SalesProduct])
async def get_my_products(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's products"""
    
    products = db.query(SalesProductDB).filter(SalesProductDB.seller_id == current_user.user_id).all()
    return products


@app.get("/categories")
async def get_categories():
    """Get list of available product categories"""
    return [
        "Textbooks",
        "Electronics",
        "Furniture",
        "Clothing",
        "Sports & Recreation",
        "Home & Kitchen",
        "Books & Media",
        "Beauty & Health",
        "Automotive",
        "Other"
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
