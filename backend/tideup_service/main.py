"""
TideeUp Service - Free donation community features
"""
from fastapi import FastAPI, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import (
    TideeUpItem, TideeUpItemCreate, TideeUpItemWithDetails,
    TideeUpFilters, ItemStatus
)
from shared.models_db import (
    TideeUpItem as TideeUpItemDB, User as UserDB, Dorm as DormDB
)
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Community Service",
    description="Free donation community features",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "tideup"}


@app.post("/items", response_model=TideeUpItem)
async def create_item(
    item_data: TideeUpItemCreate,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new free donation item"""
    
    # Get user's dorm
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create item with 48-hour expiration
    expires_at = datetime.utcnow() + timedelta(hours=48)
    
    db_item = TideeUpItemDB(
        donor_id=current_user.user_id,
        dorm_id=user.dorm_id,
        title=item_data.title,
        description=item_data.description,
        category=item_data.category,
        condition=item_data.condition,
        image_url=item_data.image_url,
        expires_at=expires_at
    )
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return db_item


@app.get("/items", response_model=List[TideeUpItemWithDetails])
async def get_items(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    condition: Optional[str] = None,
    dorm_id: Optional[int] = None,
    sort_by: str = Query("recent", regex="^(recent|most_claimed|trending)$"),
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get available TideeUp items with filtering"""
    
    # Get user's dorm
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Build query for available items
    query = db.query(TideeUpItemDB).filter(
        TideeUpItemDB.status == ItemStatus.AVAILABLE,
        TideeUpItemDB.expires_at > datetime.utcnow()
    )
    
    # Apply filters
    if category:
        query = query.filter(TideeUpItemDB.category == category)
    if condition:
        query = query.filter(TideeUpItemDB.condition == condition)
    if dorm_id:
        query = query.filter(TideeUpItemDB.dorm_id == dorm_id)
    
    # Apply sorting
    if sort_by == "recent":
        query = query.order_by(TideeUpItemDB.created_at.desc())
    elif sort_by == "most_claimed":
        # For MVP, just sort by creation time
        query = query.order_by(TideeUpItemDB.created_at.desc())
    elif sort_by == "trending":
        # For MVP, just sort by creation time
        query = query.order_by(TideeUpItemDB.created_at.desc())
    
    # Pagination
    offset = (page - 1) * per_page
    items = query.offset(offset).limit(per_page).all()
    
    # Add additional details
    result = []
    for item in items:
        item_dict = item.__dict__.copy()
        
        # Get donor and dorm info
        donor = db.query(UserDB).filter(UserDB.id == item.donor_id).first()
        dorm = db.query(DormDB).filter(DormDB.id == item.dorm_id).first()
        
        item_dict["donor_name"] = donor.name if donor else None
        item_dict["donor_dorm"] = dorm.name if dorm else None
        
        # Calculate time remaining
        time_remaining = item.expires_at - datetime.utcnow()
        if time_remaining.total_seconds() > 0:
            hours = int(time_remaining.total_seconds() // 3600)
            minutes = int((time_remaining.total_seconds() % 3600) // 60)
            item_dict["time_remaining"] = f"{hours}h {minutes}m"
        else:
            item_dict["time_remaining"] = "Expired"
        
        result.append(TideeUpItemWithDetails(**item_dict))
    
    return result


@app.get("/items/{item_id}", response_model=TideeUpItemWithDetails)
async def get_item(
    item_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific TideeUp item by ID"""
    
    item = db.query(TideeUpItemDB).filter(TideeUpItemDB.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Get donor and dorm info
    donor = db.query(UserDB).filter(UserDB.id == item.donor_id).first()
    dorm = db.query(DormDB).filter(DormDB.id == item.dorm_id).first()
    
    item_dict = item.__dict__.copy()
    item_dict["donor_name"] = donor.name if donor else None
    item_dict["donor_dorm"] = dorm.name if dorm else None
    
    # Calculate time remaining
    time_remaining = item.expires_at - datetime.utcnow()
    if time_remaining.total_seconds() > 0:
        hours = int(time_remaining.total_seconds() // 3600)
        minutes = int((time_remaining.total_seconds() % 3600) // 60)
        item_dict["time_remaining"] = f"{hours}h {minutes}m"
    else:
        item_dict["time_remaining"] = "Expired"
    
    return TideeUpItemWithDetails(**item_dict)


@app.post("/items/{item_id}/claim")
async def claim_item(
    item_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Claim a TideeUp item"""
    
    item = db.query(TideeUpItemDB).filter(TideeUpItemDB.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Check if item is still available
    if item.status != ItemStatus.AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item is no longer available"
        )
    
    # Check if item has expired
    if item.expires_at <= datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Item has expired"
        )
    
    # Donor cannot claim their own item
    if item.donor_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot claim your own item"
        )
    
    # Claim the item
    item.status = ItemStatus.CLAIMED
    item.claimed_by = current_user.user_id
    item.claimed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Item claimed successfully"}


@app.get("/items/my", response_model=List[TideeUpItemWithDetails])
async def get_my_items(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's donated items"""
    
    items = db.query(TideeUpItemDB).filter(TideeUpItemDB.donor_id == current_user.user_id).all()
    
    result = []
    for item in items:
        item_dict = item.__dict__.copy()
        
        # Get dorm info
        dorm = db.query(DormDB).filter(DormDB.id == item.dorm_id).first()
        item_dict["donor_dorm"] = dorm.name if dorm else None
        item_dict["donor_name"] = None  # It's the current user's item
        
        # Calculate time remaining
        time_remaining = item.expires_at - datetime.utcnow()
        if time_remaining.total_seconds() > 0:
            hours = int(time_remaining.total_seconds() // 3600)
            minutes = int((time_remaining.total_seconds() % 3600) // 60)
            item_dict["time_remaining"] = f"{hours}h {minutes}m"
        else:
            item_dict["time_remaining"] = "Expired"
        
        result.append(TideeUpItemWithDetails(**item_dict))
    
    return result


@app.get("/items/claimed", response_model=List[TideeUpItemWithDetails])
async def get_claimed_items(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get items claimed by current user"""
    
    items = db.query(TideeUpItemDB).filter(TideeUpItemDB.claimed_by == current_user.user_id).all()
    
    result = []
    for item in items:
        item_dict = item.__dict__.copy()
        
        # Get donor and dorm info
        donor = db.query(UserDB).filter(UserDB.id == item.donor_id).first()
        dorm = db.query(DormDB).filter(DormDB.id == item.dorm_id).first()
        
        item_dict["donor_name"] = donor.name if donor else None
        item_dict["donor_dorm"] = dorm.name if dorm else None
        item_dict["time_remaining"] = "Claimed"
        
        result.append(TideeUpItemWithDetails(**item_dict))
    
    return result


@app.delete("/items/{item_id}")
async def delete_item(
    item_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a TideeUp item (only by donor)"""
    
    item = db.query(TideeUpItemDB).filter(TideeUpItemDB.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    
    # Only donor can delete their item
    if item.donor_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(item)
    db.commit()
    
    return {"message": "Item deleted successfully"}


@app.get("/items/dorm/{dorm_id}", response_model=List[TideeUpItemWithDetails])
async def get_dorm_items(
    dorm_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all available items in a specific dorm"""
    
    items = db.query(TideeUpItemDB).filter(
        TideeUpItemDB.dorm_id == dorm_id,
        TideeUpItemDB.status == ItemStatus.AVAILABLE,
        TideeUpItemDB.expires_at > datetime.utcnow()
    ).order_by(TideeUpItemDB.created_at.desc()).all()
    
    result = []
    for item in items:
        item_dict = item.__dict__.copy()
        
        # Get donor and dorm info
        donor = db.query(UserDB).filter(UserDB.id == item.donor_id).first()
        dorm = db.query(DormDB).filter(DormDB.id == item.dorm_id).first()
        
        item_dict["donor_name"] = donor.name if donor else None
        item_dict["donor_dorm"] = dorm.name if dorm else None
        
        # Calculate time remaining
        time_remaining = item.expires_at - datetime.utcnow()
        if time_remaining.total_seconds() > 0:
            hours = int(time_remaining.total_seconds() // 3600)
            minutes = int((time_remaining.total_seconds() % 3600) // 60)
            item_dict["time_remaining"] = f"{hours}h {minutes}m"
        else:
            item_dict["time_remaining"] = "Expired"
        
        result.append(TideeUpItemWithDetails(**item_dict))
    
    return result


@app.get("/categories")
async def get_categories():
    """Get list of available TideeUp categories"""
    return [
        "Textbooks",
        "Electronics",
        "Furniture",
        "Clothing",
        "Sports & Recreation",
        "Home & Kitchen",
        "Books & Media",
        "Beauty & Health",
        "School Supplies",
        "Other"
    ]


@app.post("/cleanup-expired")
async def cleanup_expired_items(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Clean up expired items (admin endpoint)"""
    
    expired_items = db.query(TideeUpItemDB).filter(
        TideeUpItemDB.expires_at <= datetime.utcnow(),
        TideeUpItemDB.status == ItemStatus.AVAILABLE
    ).all()
    
    for item in expired_items:
        item.status = ItemStatus.EXPIRED
    
    db.commit()
    
    return {"message": f"Marked {len(expired_items)} items as expired"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
