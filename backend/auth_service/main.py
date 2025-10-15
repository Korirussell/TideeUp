"""
Authentication Service - User management and .edu verification
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from typing import List
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import User, UserCreate, Token, TokenData
from shared.models_db import User as UserDB, Dorm as DormDB
from shared.auth import (
    verify_password, get_password_hash, create_access_token, 
    get_current_user, require_edu_email, verify_edu_email
)
from datetime import timedelta

app = FastAPI(
    title="TideeUp Auth Service",
    description="User authentication and .edu verification",
    version="1.0.0"
)

security = HTTPBearer()


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "auth"}


@app.post("/register", response_model=Token)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user with .edu email verification"""
    
    # Verify .edu email
    require_edu_email(user_data.email)
    
    # Check if user already exists
    existing_user = db.query(UserDB).filter(UserDB.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Verify dorm exists
    dorm = db.query(DormDB).filter(DormDB.id == user_data.dorm_id).first()
    if not dorm:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid dorm ID"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    db_user = UserDB(
        email=user_data.email,
        password_hash=hashed_password,
        name=user_data.name,
        dorm_id=user_data.dorm_id,
        role=user_data.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(db_user.id), "email": db_user.email},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/login", response_model=Token)
async def login(email: str, password: str, db: Session = Depends(get_db)):
    """Login user with email and password"""
    
    # Verify .edu email
    require_edu_email(email)
    
    # Find user
    user = db.query(UserDB).filter(UserDB.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=User)
async def get_current_user_info(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user information"""
    
    user = db.query(UserDB).filter(UserDB.id == current_user.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@app.get("/users/{user_id}", response_model=User)
async def get_user(
    user_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user by ID"""
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@app.put("/users/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user_update: dict,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user information"""
    
    # Users can only update their own profile
    if current_user.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update allowed fields
    allowed_fields = ["name", "dorm_id", "role"]
    for field, value in user_update.items():
        if field in allowed_fields and hasattr(user, field):
            setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user


@app.get("/dorms")
async def get_dorms(db: Session = Depends(get_db)):
    """Get list of all dorms"""
    dorms = db.query(DormDB).all()
    return dorms


@app.get("/dorms/{dorm_id}")
async def get_dorm(dorm_id: int, db: Session = Depends(get_db)):
    """Get dorm by ID"""
    dorm = db.query(DormDB).filter(DormDB.id == dorm_id).first()
    if not dorm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dorm not found"
        )
    return dorm


@app.post("/verify-email")
async def verify_email(email: str):
    """Verify if email is a valid .edu email"""
    is_valid = verify_edu_email(email)
    return {"email": email, "is_valid": is_valid}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
