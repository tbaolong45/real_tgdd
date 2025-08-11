from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Orders import Order as OrderModel, OrderCreate, OrderRead, OrderUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/orders/{order_id}", response_model=OrderRead, status_code=200)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(OrderModel).filter(OrderModel.order_id == order_id)
        result = await db.execute(query)
        order = result.scalars().first()

        if not order:
            raise HTTPException(status_code=404, detail="Order not found.")

        return OrderRead.model_validate(order)
    except Exception as e:
        print(f"Error retrieving Order: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Order.")


@router.post("/orders/", response_model=OrderRead, status_code=201)
async def create_order(order: OrderCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order already exists
        result = await db.execute(
            select(OrderModel).filter(
                OrderModel.order_id == order.order_id
            )
        )
        existing_order = result.scalars().first()
        if existing_order:
            raise HTTPException(status_code=400, detail="Order already exists.")

        new_order = OrderModel(**order.dict())
        db.add(new_order)
        await db.commit()
        await db.refresh(new_order)
        return OrderRead.model_validate(new_order)
    except Exception as e:
        logger.error(f"Error creating Order: {e}")
        raise HTTPException(status_code=500, detail="Error creating Order.")


@router.put("/orders/{order_id}", response_model=OrderRead, status_code=200)
async def update_order(
    order_id: int, order: OrderRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Order exists
        query = select(OrderModel).filter(OrderModel.order_id == order_id)
        result = await db.execute(query)
        existing_order = result.scalars().first()

        if not existing_order:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Check if new Order name already exists (excluding current Order)
        order_id_check = await db.execute(
            select(OrderModel).filter(
                OrderModel.order_id == order_id,
            )
        )
        duplicate_order_id = order_id_check.scalars().first()

        if duplicate_order_id:
            raise HTTPException(
                status_code=400,
                detail=f"Order with id '{order.order_id}' already exists",
            )

        # Update Order
        for key, value in order.model_dump(exclude_unset=True).items():
            setattr(existing_order, key, value)

        await db.commit()
        await db.refresh(existing_order)

        return OrderRead.model_validate(existing_order)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating order: {e}")
        raise HTTPException(status_code=500, detail="Error updating Order.")


@router.delete("/orders/{order_id}", response_model={}, status_code=200)
async def delete_order(order_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order exists
        query = select(OrderModel).filter(OrderModel.order_id == order_id)
        result = await db.execute(query)
        existing_order = result.scalars().first()

        if not existing_order:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Delete with proper async session management
        await db.delete(existing_order)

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
        verify_query = select(OrderModel).filter(
            OrderModel.order_id == order_id
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Order - still exists after deletion",
            )

        return {"message": "Order deleted successfully", "Order_id": order_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Order: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Order: {str(e)}"
        )
