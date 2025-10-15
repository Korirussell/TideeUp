"""
Order Service - Transaction state management for sales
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
from shared.models import Order, OrderCreate, OrderStatus
from shared.models_db import Order as OrderDB, SalesProduct as SalesProductDB, User as UserDB
from shared.auth import get_current_user, TokenData

app = FastAPI(
    title="TideeUp Order Service",
    description="Transaction state management for sales",
    version="1.0.0"
)


@app.on_event("startup")
async def startup():
    """Initialize database tables"""
    create_tables()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "order"}


@app.post("/orders", response_model=Order)
async def create_order(
    order_data: OrderCreate,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new order"""
    
    # Verify product exists and is available
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order_data.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if product.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available for purchase"
        )
    
    # User cannot buy their own product
    if product.seller_id == current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot purchase your own product"
        )
    
    # Check if user already has a pending order for this product
    existing_order = db.query(OrderDB).filter(
        OrderDB.buyer_id == current_user.user_id,
        OrderDB.sales_product_id == order_data.sales_product_id,
        OrderDB.status == OrderStatus.PENDING
    ).first()
    
    if existing_order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have a pending order for this product"
        )
    
    # Create order
    db_order = OrderDB(
        buyer_id=current_user.user_id,
        sales_product_id=order_data.sales_product_id,
        status=OrderStatus.PENDING
    )
    
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    return db_order


@app.get("/orders", response_model=List[Order])
async def get_orders(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's orders"""
    
    orders = db.query(OrderDB).filter(OrderDB.buyer_id == current_user.user_id).all()
    return orders


@app.get("/orders/selling", response_model=List[Order])
async def get_selling_orders(
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get orders for products sold by current user"""
    
    # Get user's products
    user_products = db.query(SalesProductDB).filter(SalesProductDB.seller_id == current_user.user_id).all()
    product_ids = [product.id for product in user_products]
    
    # Get orders for those products
    orders = db.query(OrderDB).filter(OrderDB.sales_product_id.in_(product_ids)).all()
    return orders


@app.get("/orders/{order_id}", response_model=Order)
async def get_order(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific order by ID"""
    
    order = db.query(OrderDB).filter(OrderDB.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user is buyer or seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return order


@app.put("/orders/{order_id}/accept")
async def accept_order(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Accept an order (seller only)"""
    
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
    
    # Only seller can accept
    if product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the seller can accept orders"
        )
    
    # Check if order is in pending status
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not in pending status"
        )
    
    # Accept the order
    order.status = OrderStatus.ACCEPTED
    
    # Mark product as sold
    product.status = "sold"
    
    # Reject other pending orders for the same product
    other_orders = db.query(OrderDB).filter(
        OrderDB.sales_product_id == order.sales_product_id,
        OrderDB.id != order_id,
        OrderDB.status == OrderStatus.PENDING
    ).all()
    
    for other_order in other_orders:
        other_order.status = OrderStatus.CLOSED
    
    db.commit()
    
    return {"message": "Order accepted successfully"}


@app.put("/orders/{order_id}/reject")
async def reject_order(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Reject an order (seller only)"""
    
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
    
    # Only seller can reject
    if product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the seller can reject orders"
        )
    
    # Check if order is in pending status
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not in pending status"
        )
    
    # Reject the order
    order.status = OrderStatus.CLOSED
    
    db.commit()
    
    return {"message": "Order rejected successfully"}


@app.put("/orders/{order_id}/complete")
async def complete_order(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark order as completed (buyer or seller)"""
    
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
    
    # Check if order is in accepted status
    if order.status != OrderStatus.ACCEPTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must be accepted before completion"
        )
    
    # Complete the order
    order.status = OrderStatus.COMPLETED
    order.completed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Order completed successfully"}


@app.put("/orders/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Cancel an order (buyer only)"""
    
    order = db.query(OrderDB).filter(OrderDB.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Only buyer can cancel
    if order.buyer_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the buyer can cancel orders"
        )
    
    # Check if order is in pending status
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending orders can be cancelled"
        )
    
    # Cancel the order
    order.status = OrderStatus.CLOSED
    
    db.commit()
    
    return {"message": "Order cancelled successfully"}


@app.get("/orders/{order_id}/status")
async def get_order_status(
    order_id: int,
    current_user: TokenData = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get order status"""
    
    order = db.query(OrderDB).filter(OrderDB.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user is buyer or seller
    product = db.query(SalesProductDB).filter(SalesProductDB.id == order.sales_product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if order.buyer_id != current_user.user_id and product.seller_id != current_user.user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return {
        "order_id": order_id,
        "status": order.status,
        "created_at": order.created_at,
        "completed_at": order.completed_at
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
