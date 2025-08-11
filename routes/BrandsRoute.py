from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Brands import Brand as BrandModel, BrandCreate, BrandRead, BrandUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/brands/{brand_id}", response_model=BrandRead, status_code=200)
async def get_brand(brand_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(BrandModel).filter(BrandModel.brand_id == brand_id)
        result = await db.execute(query)
        brand = result.scalars().first()

        if not brand:
            raise HTTPException(status_code=404, detail="Order item not found.")

        return BrandRead.model_validate(brand)
    except Exception as e:
        print(f"Error retrieving Order item: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Order item.")


@router.post("/brands/", response_model=BrandRead, status_code=201)
async def create_brand(brand: BrandCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if order item already exists
        result = await db.execute(
            select(BrandModel).filter(BrandModel.brand_id == brand.brand_id)
        )
        existing_brand = result.scalars().first()
        if existing_brand:
            raise HTTPException(status_code=400, detail="Order item already exists.")

        new_brand = BrandModel(**brand.dict())
        db.add(new_brand)
        await db.commit()
        await db.refresh(new_brand)
        return BrandRead.model_validate(new_brand)
    except Exception as e:
        logger.error(f"Error creating order item: {e}")
        raise HTTPException(status_code=500, detail="Error creating Order item.")


@router.put("/brands/{brand_id}", response_model=BrandRead, status_code=200)
async def update_brand(
    brand_id: int, brand: BrandRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Order exists
        query = select(BrandModel).filter(BrandModel.brand_id == brand_id)
        result = await db.execute(query)
        existing_brand = result.scalars().first()

        if not existing_brand:
            raise HTTPException(status_code=404, detail="Order item not found.")

        brand_id_check = await db.execute(
            select(BrandModel).filter(
                BrandModel.brand_id == brand_id
            )
        )
        duplicate_brand_id = brand_id_check.scalars().first()

        if duplicate_brand_id:
            raise HTTPException(
                status_code=400,
                detail=f"Order item with id '{brand.Brand_id}' already exists",
            )

        # Update Order
        for key, value in brand.model_dump(exclude_unset=True).items():
            setattr(existing_brand, key, value)

        await db.commit()
        await db.refresh(existing_brand)

        return BrandRead.model_validate(existing_brand)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating order: {e}")
        raise HTTPException(status_code=500, detail="Error updating Order.")


@router.delete("/brands/{brand_id}", response_model={}, status_code=200)
async def delete_brand(brand_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order exists
        query = select(BrandModel).filter(
            BrandModel.brand_id == brand_id
        )
        result = await db.execute(query)
        existing_brand = result.scalars().first()

        if not existing_brand:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Delete with proper async session management
        await db.delete(existing_brand)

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
        verify_query = select(BrandModel).filter(
            BrandModel.brand_id == brand_id,
            BrandModel.brand_id == brand_id,
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Order - still exists after deletion",
            )

        return {"message": "Order deleted successfully", "Brand_id": brand_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Order: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Order: {str(e)}"
        )
