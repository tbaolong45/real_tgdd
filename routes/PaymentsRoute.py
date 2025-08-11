from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Payments import Payment as PaymentModel, PaymentCreate, PaymentRead, PaymentUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/payments/{payment_id}", response_model=PaymentRead, status_code=200)
async def get_payment(payment_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(PaymentModel).filter(PaymentModel.payment_id == payment_id)
        result = await db.execute(query)
        payment = result.scalars().first()

        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found.")

        return PaymentRead.model_validate(payment)
    except Exception as e:
        print(f"Error retrieving Payment: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Payment.")


@router.post("/payments/", response_model=PaymentRead, status_code=201)
async def create_payment(payment: PaymentCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Payment already exists
        result = await db.execute(
            select(PaymentModel).filter(
                PaymentModel.payment_id == payment.payment_id
            )
        )
        existing_payment = result.scalars().first()
        if existing_payment:
            raise HTTPException(status_code=400, detail="Payment already exists.")

        new_payment = PaymentModel(**payment.dict())
        db.add(new_payment)
        await db.commit()
        await db.refresh(new_payment)
        return PaymentRead.model_validate(new_payment)
    except Exception as e:
        logger.error(f"Error creating Payment: {e}")
        raise HTTPException(status_code=500, detail="Error creating Payment.")


@router.put("/payments/{payment_id}", response_model=PaymentRead, status_code=200)
async def update_payment(
    payment_id: int, payment: PaymentRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Payment exists
        query = select(PaymentModel).filter(PaymentModel.payment_id == payment_id)
        result = await db.execute(query)
        existing_payment = result.scalars().first()

        if not existing_payment:
            raise HTTPException(status_code=404, detail="Payment not found.")

        # Check if new Payment name already exists (excluding current Payment)
        payment_id_check = await db.execute(
            select(PaymentModel).filter(
                PaymentModel.payment_id == payment_id,
            )
        )
        duplicate_payment_id = payment_id_check.scalars().first()

        if duplicate_payment_id:
            raise HTTPException(
                status_code=400,
                detail=f"Payment with id '{payment.payment_id}' already exists",
            )

        # Update Payment
        for key, value in payment.model_dump(exclude_unset=True).items():
            setattr(existing_payment, key, value)

        await db.commit()
        await db.refresh(existing_payment)

        return PaymentRead.model_validate(existing_payment)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating Payment: {e}")
        raise HTTPException(status_code=500, detail="Error updating Payment.")


@router.delete("/payments/{payment_id}", response_model={}, status_code=200)
async def delete_payment(payment_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Payment exists
        query = select(PaymentModel).filter(PaymentModel.payment_id == payment_id)
        result = await db.execute(query)
        existing_payment = result.scalars().first()

        if not existing_payment:
            raise HTTPException(status_code=404, detail="Payment not found.")

        # Delete with proper async session management
        await db.delete(existing_payment)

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
        verify_query = select(PaymentModel).filter(
            PaymentModel.payment_id == payment_id
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Payment - still exists after deletion",
            )

        return {"message": "Payment deleted successfully", "Payment_id": payment_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Payment: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Payment: {str(e)}"
        )
