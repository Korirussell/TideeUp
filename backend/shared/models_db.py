"""
SQLAlchemy database models
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from .models import UserRole, ProductCondition, OrderStatus, ItemStatus, ReputationEventType, BadgeType


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    dorm_id = Column(Integer, ForeignKey("dorms.id"), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    reputation_score = Column(Integer, default=0)
    total_donations = Column(Integer, default=0)
    total_claims = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    dorm = relationship("Dorm", back_populates="users")
    sales_products = relationship("SalesProduct", back_populates="seller")
    tideup_items = relationship("TideeUpItem", back_populates="donor")
    orders_as_buyer = relationship("Order", foreign_keys="Order.buyer_id", back_populates="buyer")
    orders_as_seller = relationship("Order", foreign_keys="SalesProduct.seller_id", back_populates="seller")
    reputation_events = relationship("ReputationEvent", back_populates="user")
    user_badges = relationship("UserBadge", back_populates="user")
    messages_sent = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")


class Dorm(Base):
    __tablename__ = "dorms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    university_id = Column(Integer, default=1)

    # Relationships
    users = relationship("User", back_populates="dorm")
    sales_products = relationship("SalesProduct", back_populates="dorm")
    tideup_items = relationship("TideeUpItem", back_populates="dorm")


class SalesProduct(Base):
    __tablename__ = "sales_products"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dorm_id = Column(Integer, ForeignKey("dorms.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    condition = Column(Enum(ProductCondition), nullable=False)
    image_url = Column(String, nullable=True)
    preferred_meeting_location = Column(String, nullable=True)
    status = Column(Enum(ItemStatus), default=ItemStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    seller = relationship("User", back_populates="sales_products")
    dorm = relationship("Dorm", back_populates="sales_products")
    orders = relationship("Order", back_populates="product")


class TideeUpItem(Base):
    __tablename__ = "tideup_items"

    id = Column(Integer, primary_key=True, index=True)
    donor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dorm_id = Column(Integer, ForeignKey("dorms.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String, nullable=False)
    condition = Column(Enum(ProductCondition), nullable=False)
    image_url = Column(String, nullable=True)
    status = Column(Enum(ItemStatus), default=ItemStatus.AVAILABLE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    claimed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    claimed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    donor = relationship("User", foreign_keys=[donor_id], back_populates="tideup_items")
    dorm = relationship("Dorm", back_populates="tideup_items")
    claimed_by_user = relationship("User", foreign_keys=[claimed_by])
    reputation_events = relationship("ReputationEvent", back_populates="tideup_item")


class Order(Base):
    __tablename__ = "sales_orders"

    id = Column(Integer, primary_key=True, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    sales_product_id = Column(Integer, ForeignKey("sales_products.id"), nullable=False)
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    buyer = relationship("User", foreign_keys=[buyer_id], back_populates="orders_as_buyer")
    product = relationship("SalesProduct", back_populates="orders")
    messages = relationship("Message", back_populates="order")


class ReputationEvent(Base):
    __tablename__ = "reputation_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_type = Column(Enum(ReputationEventType), nullable=False)
    points = Column(Integer, nullable=False)
    tideup_item_id = Column(Integer, ForeignKey("tideup_items.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="reputation_events")
    tideup_item = relationship("TideeUpItem", back_populates="reputation_events")


class UserBadge(Base):
    __tablename__ = "user_badges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    badge_type = Column(Enum(BadgeType), nullable=False)
    earned_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User", back_populates="user_badges")


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("sales_orders.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="messages_sent")
    order = relationship("Order", back_populates="messages")


class LeaderboardCache(Base):
    __tablename__ = "leaderboard_cache"

    id = Column(Integer, primary_key=True, index=True)
    dorm_id = Column(Integer, ForeignKey("dorms.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rank = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)
    last_updated = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    dorm = relationship("Dorm")
    user = relationship("User")
