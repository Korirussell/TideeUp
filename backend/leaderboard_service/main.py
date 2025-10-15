"""
Leaderboard Service - Real-time leaderboard rankings and caching
"""
from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import json
import asyncio
from datetime import datetime, timedelta
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import LeaderboardEntry
from shared.models_db import (
    User as UserDB, Dorm as DormDB, UserBadge as UserBadgeDB,
    LeaderboardCache as LeaderboardCacheDB
)
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Leaderboard Service",
    description="Real-time leaderboard rankings and caching",
    version="1.0.0"
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.dorm_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, dorm_id: int = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        if dorm_id:
            if dorm_id not in self.dorm_connections:
                self.dorm_connections[dorm_id] = []
            self.dorm_connections[dorm_id].append(websocket)

    def disconnect(self, websocket: WebSocket, dorm_id: int = None):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if dorm_id and dorm_id in self.dorm_connections:
            if websocket in self.dorm_connections[dorm_id]:
                self.dorm_connections[dorm_id].remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

    async def broadcast_to_dorm(self, dorm_id: int, message: str):
        if dorm_id in self.dorm_connections:
            for connection in self.dorm_connections[dorm_id]:
                try:
                    await connection.send_text(message)
                except:
                    pass

manager = ConnectionManager()


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "leaderboard"}


@app.get("/leaderboard/dorm/{dorm_id}", response_model=List[LeaderboardEntry])
async def get_dorm_leaderboard(
    dorm_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get leaderboard for a specific dorm"""
    
    # Check if we have cached data
    cached_entries = db.query(LeaderboardCacheDB).filter(
        LeaderboardCacheDB.dorm_id == dorm_id
    ).order_by(LeaderboardCacheDB.rank.asc()).limit(limit).all()
    
    # If cache is recent (less than 5 minutes old), use it
    if cached_entries and cached_entries[0].last_updated > datetime.utcnow() - timedelta(minutes=5):
        result = []
        for entry in cached_entries:
            user = db.query(UserDB).filter(UserDB.id == entry.user_id).first()
            if user:
                # Get user's badges
                badges = db.query(UserBadgeDB).filter(UserBadgeDB.user_id == user.id).all()
                badge_types = [badge.badge_type.value for badge in badges]
                
                leaderboard_entry = LeaderboardEntry(
                    user_id=user.id,
                    user_name=user.name,
                    dorm_name=entry.dorm.name if hasattr(entry, 'dorm') else "Unknown",
                    rank=entry.rank,
                    score=entry.score,
                    total_donations=user.total_donations,
                    badges=badge_types
                )
                result.append(leaderboard_entry)
        return result
    
    # Otherwise, calculate fresh leaderboard
    return await calculate_dorm_leaderboard(dorm_id, limit, db)


async def calculate_dorm_leaderboard(dorm_id: int, limit: int, db: Session) -> List[LeaderboardEntry]:
    """Calculate fresh dorm leaderboard"""
    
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
        
        # Update cache
        cache_entry = db.query(LeaderboardCacheDB).filter(
            LeaderboardCacheDB.dorm_id == dorm_id,
            LeaderboardCacheDB.user_id == user.id
        ).first()
        
        if cache_entry:
            cache_entry.rank = rank
            cache_entry.score = user.reputation_score
            cache_entry.last_updated = datetime.utcnow()
        else:
            cache_entry = LeaderboardCacheDB(
                dorm_id=dorm_id,
                user_id=user.id,
                rank=rank,
                score=user.reputation_score
            )
            db.add(cache_entry)
    
    db.commit()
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


@app.get("/leaderboard/user/{user_id}/rank")
async def get_user_rank(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user's rank in their dorm and campus"""
    
    user = db.query(UserDB).filter(UserDB.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get dorm rank
    dorm_users_ahead = db.query(UserDB).filter(
        UserDB.dorm_id == user.dorm_id,
        UserDB.reputation_score > user.reputation_score,
        UserDB.is_active == True
    ).count()
    dorm_rank = dorm_users_ahead + 1
    
    # Get campus rank
    campus_users_ahead = db.query(UserDB).filter(
        UserDB.reputation_score > user.reputation_score,
        UserDB.is_active == True
    ).count()
    campus_rank = campus_users_ahead + 1
    
    # Get total users in dorm and campus
    total_dorm_users = db.query(UserDB).filter(
        UserDB.dorm_id == user.dorm_id,
        UserDB.is_active == True
    ).count()
    
    total_campus_users = db.query(UserDB).filter(UserDB.is_active == True).count()
    
    return {
        "user_id": user_id,
        "dorm_rank": dorm_rank,
        "campus_rank": campus_rank,
        "total_dorm_users": total_dorm_users,
        "total_campus_users": total_campus_users,
        "reputation_score": user.reputation_score
    }


@app.post("/leaderboard/refresh/{dorm_id}")
async def refresh_dorm_leaderboard(
    dorm_id: int,
    db: Session = Depends(get_db)
):
    """Force refresh of dorm leaderboard cache"""
    
    # Clear existing cache for this dorm
    db.query(LeaderboardCacheDB).filter(LeaderboardCacheDB.dorm_id == dorm_id).delete()
    db.commit()
    
    # Calculate fresh leaderboard
    leaderboard = await calculate_dorm_leaderboard(dorm_id, 10, db)
    
    # Broadcast update to dorm connections
    message = {
        "type": "leaderboard_update",
        "dorm_id": dorm_id,
        "leaderboard": [entry.dict() for entry in leaderboard]
    }
    await manager.broadcast_to_dorm(dorm_id, json.dumps(message))
    
    return {"message": f"Leaderboard refreshed for dorm {dorm_id}"}


@app.post("/leaderboard/refresh/all")
async def refresh_all_leaderboards(db: Session = Depends(get_db)):
    """Force refresh of all leaderboard caches"""
    
    # Clear all cache
    db.query(LeaderboardCacheDB).delete()
    db.commit()
    
    # Get all dorms
    dorms = db.query(DormDB).all()
    
    refreshed_dorms = []
    for dorm in dorms:
        await calculate_dorm_leaderboard(dorm.id, 10, db)
        refreshed_dorms.append(dorm.id)
    
    # Broadcast update to all connections
    message = {
        "type": "global_leaderboard_update",
        "refreshed_dorms": refreshed_dorms
    }
    await manager.broadcast(json.dumps(message))
    
    return {"message": f"All leaderboards refreshed for {len(refreshed_dorms)} dorms"}


@app.websocket("/ws/leaderboard/{dorm_id}")
async def websocket_leaderboard(websocket: WebSocket, dorm_id: int):
    """WebSocket endpoint for real-time leaderboard updates"""
    
    await manager.connect(websocket, dorm_id)
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, dorm_id)


@app.websocket("/ws/leaderboard/global")
async def websocket_global_leaderboard(websocket: WebSocket):
    """WebSocket endpoint for global leaderboard updates"""
    
    await manager.connect(websocket)
    
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.get("/stats/leaderboard")
async def get_leaderboard_stats(db: Session = Depends(get_db)):
    """Get leaderboard statistics"""
    
    total_users = db.query(UserDB).filter(UserDB.is_active == True).count()
    total_dorms = db.query(DormDB).count()
    
    # Get top performer
    top_user = db.query(UserDB).filter(UserDB.is_active == True).order_by(
        UserDB.reputation_score.desc()
    ).first()
    
    # Get most active dorm
    dorm_stats = db.query(
        UserDB.dorm_id,
        db.func.sum(UserDB.reputation_score).label('total_score'),
        db.func.count(UserDB.id).label('user_count')
    ).filter(UserDB.is_active == True).group_by(UserDB.dorm_id).order_by(
        db.func.sum(UserDB.reputation_score).desc()
    ).first()
    
    most_active_dorm = None
    if dorm_stats:
        dorm = db.query(DormDB).filter(DormDB.id == dorm_stats.dorm_id).first()
        most_active_dorm = {
            "dorm_name": dorm.name if dorm else "Unknown",
            "total_score": dorm_stats.total_score,
            "user_count": dorm_stats.user_count
        }
    
    return {
        "total_users": total_users,
        "total_dorms": total_dorms,
        "top_user": {
            "name": top_user.name,
            "score": top_user.reputation_score,
            "dorm": top_user.dorm.name if top_user.dorm else "Unknown"
        } if top_user else None,
        "most_active_dorm": most_active_dorm
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)
