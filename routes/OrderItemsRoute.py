from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.OrderItems import OrderItem as OrderItemModel, OrderItemCreate, OrderItemRead, OrderItemUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/order_items/{order_item_id}", response_model=OrderItemRead, status_code=200)
async def get_order_item(order_item_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(OrderItemModel).filter(OrderItemModel.order_item_id == order_item_id)
        result = await db.execute(query)
        order_item = result.scalars().first()

        if not order_item:
            raise HTTPException(status_code=404, detail="Order item not found.")

        return OrderItemRead.model_validate(order_item)
    except Exception as e:
        print(f"Error retrieving Order item: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Order item.")


@router.post("/order_items/", response_model=OrderItemRead, status_code=201)
async def create_order_item(order_item: OrderItemCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if order item already exists
        result = await db.execute(
            select(OrderItemModel).filter(
                OrderItemModel.order_item_id == order_item.order_item_id,
                OrderItemModel.order_id == order_item.order_id
            )
        )
        existing_order_item = result.scalars().first()
        if existing_order_item:
            raise HTTPException(status_code=400, detail="Order item already exists.")

        new_order_item = OrderItemModel(**order_item.dict())
        db.add(new_order_item)
        await db.commit()
        await db.refresh(new_order_item)
        return OrderItemRead.model_validate(new_order_item)
    except Exception as e:
        logger.error(f"Error creating order item: {e}")
        raise HTTPException(status_code=500, detail="Error creating Order item.")


@router.put("/order_items/{order_item_id}", response_model=OrderItemRead, status_code=200)
async def update_order_item(
    order_id: int, order_item_id: int, order_item: OrderItemRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Order exists
        query = select(OrderItemModel).filter(OrderItemModel.order_item_id == order_item_id)
        result = await db.execute(query)
        existing_order_item = result.scalars().first()

        if not existing_order_item:
            raise HTTPException(status_code=404, detail="Order item not found.")

        order_item_id_check = await db.execute(
            select(OrderItemModel).filter(
                OrderItemModel.order_item_id == order_item_id,
                OrderItemModel.order_id == order_id,
            )
        )
        duplicate_order_item_id = order_item_id_check.scalars().first()

        if duplicate_order_item_id:
            raise HTTPException(
                status_code=400,
                detail=f"Order item with id '{order_item.order_item_id}' already exists",
            )

        # Update Order
        for key, value in order_item.model_dump(exclude_unset=True).items():
            setattr(existing_order_item, key, value)

        await db.commit()
        await db.refresh(existing_order_item)

        return OrderItemRead.model_validate(existing_order_item)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating order: {e}")
        raise HTTPException(status_code=500, detail="Error updating Order.")


@router.delete("/order_items/{order_item_id}", response_model={}, status_code=200)
async def delete_order_item(order_item_id: int, order_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order exists
        query = select(OrderItemModel).filter(
            OrderItemModel.order_id == order_id,
            OrderItemModel.order_item_id == order_item_id,
        )
        result = await db.execute(query)
        existing_order_item = result.scalars().first()

        if not existing_order_item:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Delete with proper async session management
        await db.delete(existing_order_item)

        # Commit the transaction
        try:
            await db.commit()
        except Exception as commit_error:
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail=f"Failed to commit delete operation: {str(commit_error)}",
            )

        # Verify deletion
        verify_query = select(OrderItemModel).filter(
            OrderItemModel.order_id == order_id,
            OrderItemModel.order_item_id == order_item_id,
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Order - still exists after deletion",
            )

        return {"message": "Order deleted successfully", "Order_id": order_id, "Order_item_id": order_item_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Order: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Order: {str(e)}"
        )
