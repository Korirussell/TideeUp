"""
Messaging Service - Buyer-seller communication
"""
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import sys
import os

# Add shared module to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from shared.database import get_db, create_tables
from shared.models import Message, MessageCreate
from shared.models_db import Message as MessageDB, Order as OrderDB, User as UserDB, SalesProduct as SalesProductDB
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Messaging Service",
    description="Buyer-seller communication system",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "messaging"}


@app.post("/messages", response_model=Message)
async def create_message(
    message_data: MessageCreate,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new message"""
    
    # Verify order exists and user is part of it
    order = db.query(OrderDB).filter(OrderDB.id == message_data.order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get product to verify seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if user is buyer or seller
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Create message
    db_message = MessageDB(
        sender_id=current_user.user_id,
        order_id=message_data.order_id,
        content=message_data.content
    )
    
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    
    return db_message


@app.get("/messages/order/{order_id}", response_model=List[Message])
async def get_order_messages(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all messages for an order"""
    
    # Verify order exists and user is part of it
    order = db.query(OrderDB).filter(OrderDB.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get product to verify seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if user is buyer or seller
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get messages
    messages = db.query(MessageDB).filter(
        MessageDB.order_id == order_id
    ).order_by(MessageDB.created_at.asc()).all()
    
    return messages


@app.get("/messages/{message_id}", response_model=Message)
async def get_message(
    message_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific message by ID"""
    
    message = db.query(MessageDB).filter(MessageDB.id == message_id).first()
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Verify order exists and user is part of it
    order = db.query(OrderDB).filter(OrderDB.id == message.order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get product to verify seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if user is buyer or seller
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return message


@app.get("/conversations", response_model=List[dict])
async def get_user_conversations(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all conversations for current user"""
    
    # Get orders where user is buyer or seller
    user_orders = db.query(OrderDB).filter(OrderDB.buyer_id == current_user.user_id).all()
    
    # Get orders where user is seller
    user_products = db.query(SalesProductDB).filter(SalesProductDB.seller_id == current_user.user_id).all()
    product_ids = [product.id for product in user_products]
    seller_orders = db.query(OrderDB).filter(OrderDB.sales_product_id.in_(product_ids)).all()
    
    all_orders = user_orders + seller_orders
    
    conversations = []
    for order in all_orders:
        # Get product info
        product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
        if not product:
            continue
        
        # Get latest message
        latest_message = db.query(MessageDB).filter(
            MessageDB.order_id == order.id
        ).order_by(MessageDB.created_at.desc()).first()
        
        # Get other participant
        if order.buyer_id == current_user.user_id:
            other_user = db.query(UserDB).filter(UserDB.id == product.seller_id).first()
            other_user_name = other_user.name if other_user else "Unknown"
        else:
            other_user = db.query(UserDB).filter(UserDB.id == order.buyer_id).first()
            other_user_name = other_user.name if other_user else "Unknown"
        
        conversation = {
            "order_id": order.id,
            "product_title": product.title,
            "product_id": product.id,
            "other_user_name": other_user_name,
            "order_status": order.status,
            "latest_message": latest_message.content if latest_message else None,
            "latest_message_time": latest_message.created_at if latest_message else None,
            "created_at": order.created_at
        }
        conversations.append(conversation)
    
    # Sort by latest message time
    conversations.sort(key=lambda x: x["latest_message_time"] or x["created_at"], reverse=True)
    
    return conversations


@app.get("/conversations/{order_id}/participants")
async def get_conversation_participants(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get participants in a conversation"""
    
    # Verify order exists and user is part of it
    order = db.query(OrderDB).filter(OrderDB.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get product to verify seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if user is buyer or seller
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Get buyer and seller info
    buyer = db.query(UserDB).filter(UserDB.id == order.buyer_id).first()
    seller = db.query(UserDB).filter(UserDB.id == product.seller_id).first()
    
    return {
        "buyer": {
            "id": buyer.id,
            "name": buyer.name,
            "email": buyer.email
        } if buyer else None,
        "seller": {
            "id": seller.id,
            "name": seller.name,
            "email": seller.email
        } if seller else None,
        "current_user_role": "buyer" if order.buyer_id == current_user.user_id else "seller"
    }


@app.delete("/messages/{message_id}")
async def delete_message(
    message_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a message (only by sender)"""
    
    message = db.query(MessageDB).filter(MessageDB.id == message_id).first()
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Only sender can delete their message
    if message.sender_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    db.delete(message)
    db.commit()
    
    return {"message": "Message deleted successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)
