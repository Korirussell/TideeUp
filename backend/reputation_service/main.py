"""
Reputation Service - Points calculation and gamification system
"""
from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import (
    ReputationEvent, ReputationEventBase, LeaderboardEntry,
    UserBadge, BadgeType, ReputationEventType
)
from shared.models_db import (
    ReputationEvent as ReputationEventDB, User as UserDB, 
    UserBadge as UserBadgeDB, TideeUpItem as TideeUpItemDB,
    Dorm as DormDB
)
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Reputation Service",
    description="Points calculation and gamification system",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "reputation"}


@app.post("/events", response_model=ReputationEvent)
async def create_reputation_event(
    event_data: ReputationEventBase,
    db: Session = Depends(get_db)
):
    """Create a new reputation event"""
    
    # Verify user exists
    user = db.query(UserDB).filter(UserDB.id == event_data.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Create reputation event
    db_event = ReputationEventDB(
        user_id=event_data.user_id,
        event_type=event_data.event_type,
        points=event_data.points,
        tideup_item_id=event_data.tideup_item_id
    )
    
    db.add(db_event)
    
    # Update user's reputation score
    user.reputation_score += event_data.points
    
    # Update donation/claim counters
    if event_data.event_type == ReputationEventType.DONATED:
        user.total_donations += 1
    elif event_data.event_type in [ReputationEventType.CLAIMED_WITHIN_24H, ReputationEventType.CLAIMED_24_48H]:
        user.total_claims += 1
    
    db.commit()
    db.refresh(db_event)
    
    return db_event


@app.get("/users/{user_id}/score")
async def get_user_score(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user's current reputation score and stats"""
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "user_id": user_id,
        "reputation_score": user.reputation_score,
        "total_donations": user.total_donations,
        "total_claims": user.total_claims
    }


@app.get("/users/{user_id}/events", response_model=List[ReputationEvent])
async def get_user_events(
    user_id: int,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get user's reputation events history"""
    
    events = db.query(ReputationEventDB).filter(
        ReputationEventDB.user_id == user_id
    ).order_by(ReputationEventDB.created_at.desc()).limit(limit).all()
    
    return events


@app.get("/leaderboard/dorm/{dorm_id}", response_model=List[LeaderboardEntry])
async def get_dorm_leaderboard(
    dorm_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get leaderboard for a specific dorm"""
    
    # Get top users in dorm by reputation score
    users = db.query(UserDB).filter(
        UserDB.dorm_id == dorm_id,
        UserDB.is_active == True
    ).order_by(UserDB.reputation_score.desc()).limit(limit).all()
    
    # Get dorm name
    dorm = db.query(DormDB).filter(DormDB.id == dorm_id).first()
    dorm_name = dorm.name if dorm else "Unknown Dorm"
    
    result = []
    for rank, user in enumerate(users, 1):
        # Get user's badges
        badges = db.query(UserBadgeDB).filter(UserBadgeDB.user_id == user.id).all()
        badge_types = [badge.badge_type.value for badge in badges]
        
        entry = LeaderboardEntry(
            user_id=user.id,
            user_name=user.name,
            dorm_name=dorm_name,
            rank=rank,
            score=user.reputation_score,
            total_donations=user.total_donations,
            badges=badge_types
        )
        result.append(entry)
    
    return result


@app.get("/leaderboard/campus", response_model=List[LeaderboardEntry])
async def get_campus_leaderboard(
    limit: int = 25,
    db: Session = Depends(get_db)
):
    """Get campus-wide leaderboard"""
    
    # Get top users across all dorms
    users = db.query(UserDB).filter(
        UserDB.is_active == True
    ).order_by(UserDB.reputation_score.desc()).limit(limit).all()
    
    result = []
    for rank, user in enumerate(users, 1):
        # Get user's dorm name
        dorm = db.query(DormDB).filter(DormDB.id == user.dorm_id).first()
        dorm_name = dorm.name if dorm else "Unknown Dorm"
        
        # Get user's badges
        badges = db.query(UserBadgeDB).filter(UserBadgeDB.user_id == user.id).all()
        badge_types = [badge.badge_type.value for badge in badges]
        
        entry = LeaderboardEntry(
            user_id=user.id,
            user_name=user.name,
            dorm_name=dorm_name,
            rank=rank,
            score=user.reputation_score,
            total_donations=user.total_donations,
            badges=badge_types
        )
        result.append(entry)
    
    return result


@app.get("/users/{user_id}/badges", response_model=List[UserBadge])
async def get_user_badges(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user's earned badges"""
    
    badges = db.query(UserBadgeDB).filter(UserBadgeDB.user_id == user_id).all()
    return badges


@app.post("/users/{user_id}/badges/{badge_type}")
async def award_badge(
    user_id: int,
    badge_type: BadgeType,
    db: Session = Depends(get_db)
):
    """Award a badge to a user"""
    
    # Check if user exists
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user already has this badge
    existing_badge = db.query(UserBadgeDB).filter(
        UserBadgeDB.user_id == user_id,
        UserBadgeDB.badge_type == badge_type
    ).first()
    
    if existing_badge:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has this badge"
        )
    
    # Award the badge
    badge = UserBadgeDB(
        user_id=user_id,
        badge_type=badge_type
    )
    
    db.add(badge)
    db.commit()
    db.refresh(badge)
    
    return badge


@app.post("/check-badges/{user_id}")
async def check_and_award_badges(
    user_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Check if user qualifies for any new badges"""
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    awarded_badges = []
    
    # Check for First Donation badge
    if user.total_donations >= 1:
        existing = db.query(UserBadgeDB).filter(
            UserBadgeDB.user_id == user_id,
            UserBadgeDB.badge_type == BadgeType.FIRST_DONATION
        ).first()
        if not existing:
            badge = UserBadgeDB(user_id=user_id, badge_type=BadgeType.FIRST_DONATION)
            db.add(badge)
            awarded_badges.append("first_donation")
    
    # Check for Community Helper badge
    if user.total_donations >= 10:
        existing = db.query(UserBadgeDB).filter(
            UserBadgeDB.user_id == user_id,
            UserBadgeDB.badge_type == BadgeType.COMMUNITY_HELPER
        ).first()
        if not existing:
            badge = UserBadgeDB(user_id=user_id, badge_type=BadgeType.COMMUNITY_HELPER)
            db.add(badge)
            awarded_badges.append("community_helper")
    
    # Check for Eco-Warrior badge
    if user.total_donations >= 20:
        existing = db.query(UserBadgeDB).filter(
            UserBadgeDB.user_id == user_id,
            UserBadgeDB.badge_type == BadgeType.ECO_WARRIOR
        ).first()
        if not existing:
            badge = UserBadgeDB(user_id=user_id, badge_type=BadgeType.ECO_WARRIOR)
            db.add(badge)
            awarded_badges.append("eco_warrior")
    
    # Check for Hall Champion badge (top donor in dorm this month)
    if user.total_donations >= 5:
        # Get top donor in dorm this month
        top_donor = db.query(UserDB).filter(
            UserDB.dorm_id == user.dorm_id,
            UserDB.id != user_id
        ).order_by(UserDB.reputation_score.desc()).first()
        
        if not top_donor or user.reputation_score > top_donor.reputation_score:
            existing = db.query(UserBadgeDB).filter(
                UserBadgeDB.user_id == user_id,
                UserBadgeDB.badge_type == BadgeType.HALL_CHAMPION
            ).first()
            if not existing:
                badge = UserBadgeDB(user_id=user_id, badge_type=BadgeType.HALL_CHAMPION)
                db.add(badge)
                awarded_badges.append("hall_champion")
    
    db.commit()
    
    return {"awarded_badges": awarded_badges}


@app.get("/stats/dorm/{dorm_id}")
async def get_dorm_stats(
    dorm_id: int,
    db: Session = Depends(get_db)
):
    """Get statistics for a specific dorm"""
    
    # Get dorm info
    dorm = db.query(DormDB).filter(DormDB.id == dorm_id).first()
    if not dorm:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dorm not found"
        )
    
    # Get dorm statistics
    total_users = db.query(UserDB).filter(UserDB.dorm_id == dorm_id).count()
    active_users = db.query(UserDB).filter(
        UserDB.dorm_id == dorm_id,
        UserDB.is_active == True
    ).count()
    
    total_donations = db.query(UserDB).filter(UserDB.dorm_id == dorm_id).with_entities(
        db.func.sum(UserDB.total_donations)
    ).scalar() or 0
    
    # Get top donor
    top_donor = db.query(UserDB).filter(
        UserDB.dorm_id == dorm_id
    ).order_by(UserDB.reputation_score.desc()).first()
    
    return {
        "dorm_id": dorm_id,
        "dorm_name": dorm.name,
        "total_users": total_users,
        "active_users": active_users,
        "total_donations": total_donations,
        "top_donor": top_donor.name if top_donor else None,
        "top_donor_score": top_donor.reputation_score if top_donor else 0
    }


@app.get("/stats/platform")
async def get_platform_stats(db: Session = Depends(get_db)):
    """Get platform-wide statistics"""
    
    total_users = db.query(UserDB).count()
    active_users = db.query(UserDB).filter(UserDB.is_active == True).count()
    
    total_donations = db.query(UserDB).with_entities(
        db.func.sum(UserDB.total_donations)
    ).scalar() or 0
    
    total_claims = db.query(UserDB).with_entities(
        db.func.sum(UserDB.total_claims)
    ).scalar() or 0
    
    # Estimate items saved from landfill (assume each donation saves 1 item)
    items_saved = total_donations
    
    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_donations": total_donations,
        "total_claims": total_claims,
        "items_saved_from_landfill": items_saved
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
