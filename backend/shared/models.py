"""
Shared data models and schemas for TideeUp microservices
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    BUYER = "buyer"
    SELLER = "seller"
    DONOR = "donor"
    RECEIVER = "receiver"


class ProductCondition(str, Enum):
    NEW = "new"
    LIKE_NEW = "like_new"
    GOOD = "good"
    FAIR = "fair"


class OrderStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    COMPLETED = "completed"
    CLOSED = "closed"


class ItemStatus(str, Enum):
    ACTIVE = "active"
    SOLD = "sold"
    DELISTED = "delisted"
    AVAILABLE = "available"
    CLAIMED = "claimed"
    EXPIRED = "expired"


class ReputationEventType(str, Enum):
    DONATED = "donated"
    CLAIMED_WITHIN_24H = "claimed_within_24h"
    CLAIMED_24_48H = "claimed_24_48h"
    UPVOTED = "upvoted"
    SPAM_VIOLATION = "spam_violation"
    INACTIVITY = "inactivity"


# Base Models
class UserBase(BaseModel):
    email: EmailStr
    name: str
    dorm_id: int
    role: UserRole


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    reputation_score: int = 0
    total_donations: int = 0
    total_claims: int = 0
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True


class DormBase(BaseModel):
    name: str
    latitude: float
    longitude: float
    university_id: int = 1  # Default to single university for MVP


class Dorm(DormBase):
    id: int

    class Config:
        from_attributes = True


# Sales Models
class SalesProductBase(BaseModel):
    title: str
    description: str
    price: float
    category: str
    condition: ProductCondition
    image_url: Optional[str] = None
    preferred_meeting_location: Optional[str] = None


class SalesProductCreate(SalesProductBase):
    pass


class SalesProduct(SalesProductBase):
    id: int
    seller_id: int
    status: ItemStatus
    created_at: datetime

    class Config:
        from_attributes = True


class SalesProductWithDistance(SalesProduct):
    distance_miles: Optional[float] = None
    distance_label: Optional[str] = None
    seller_name: Optional[str] = None
    seller_dorm: Optional[str] = None


# TideeUp Models
class TideeUpItemBase(BaseModel):
    title: str
    description: str
    category: str
    condition: ProductCondition
    image_url: Optional[str] = None


class TideeUpItemCreate(TideeUpItemBase):
    pass


class TideeUpItem(TideeUpItemBase):
    id: int
    donor_id: int
    dorm_id: int
    status: ItemStatus
    created_at: datetime
    expires_at: datetime
    claimed_by: Optional[int] = None
    claimed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TideeUpItemWithDetails(TideeUpItem):
    donor_name: Optional[str] = None
    donor_dorm: Optional[str] = None
    time_remaining: Optional[str] = None


# Order Models
class OrderBase(BaseModel):
    buyer_id: int
    sales_product_id: int


class OrderCreate(OrderBase):
    pass


class Order(OrderBase):
    id: int
    status: OrderStatus
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Reputation Models
class ReputationEventBase(BaseModel):
    user_id: int
    event_type: ReputationEventType
    points: int
    tideup_item_id: Optional[int] = None


class ReputationEvent(ReputationEventBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class LeaderboardEntry(BaseModel):
    user_id: int
    user_name: str
    dorm_name: str
    rank: int
    score: int
    total_donations: int
    badges: List[str] = []


class BadgeType(str, Enum):
    FIRST_DONATION = "first_donation"
    COMMUNITY_HELPER = "community_helper"
    ECO_WARRIOR = "eco_warrior"
    SPEED_DONOR = "speed_donor"
    HALL_CHAMPION = "hall_champion"


class UserBadge(BaseModel):
    id: int
    user_id: int
    badge_type: BadgeType
    earned_at: datetime

    class Config:
        from_attributes = True


# Message Models
class MessageBase(BaseModel):
    content: str
    order_id: int


class MessageCreate(MessageBase):
    pass


class Message(MessageBase):
    id: int
    sender_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# API Response Models
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    pages: int


# Geo-spatial Models
class GeoLocation(BaseModel):
    latitude: float
    longitude: float


class DistanceResult(BaseModel):
    distance_miles: float
    distance_label: str
    walk_time_minutes: Optional[int] = None


# Search and Filter Models
class ProductSearchFilters(BaseModel):
    category: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    condition: Optional[ProductCondition] = None
    max_distance_miles: Optional[float] = None
    dorm_id: Optional[int] = None


class TideeUpFilters(BaseModel):
    category: Optional[str] = None
    condition: Optional[ProductCondition] = None
    dorm_id: Optional[int] = None
    sort_by: str = "recent"  # recent, most_claimed, trending


# Authentication Models
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    user_id: Optional[int] = None
    email: Optional[str] = None


# Statistics Models
class DormStats(BaseModel):
    dorm_id: int
    dorm_name: str
    total_donations: int
    total_sales: int
    active_users: int
    top_donor: Optional[str] = None


class PlatformStats(BaseModel):
    total_users: int
    total_donations: int
    total_sales: int
    active_listings: int
    items_saved_from_landfill: int
