from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Categories import Category as CategoryModel, CategoryCreate, CategoryRead, CategoryUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/categories/{category_id}", response_model=CategoryRead, status_code=200)
async def get_Category(category_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(CategoryModel).filter(CategoryModel.category_id == category_id)
        result = await db.execute(query)
        category = result.scalars().first()

        if not category:
            raise HTTPException(status_code=404, detail="Order item not found.")

        return CategoryRead.model_validate(category)
    except Exception as e:
        print(f"Error retrieving Order item: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Order item.")


@router.post("/categories/", response_model=CategoryRead, status_code=201)
async def create_Category(category: CategoryCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if order item already exists
        result = await db.execute(
            select(CategoryModel).filter(CategoryModel.category_id == category.category_id)
        )
        existing_category = result.scalars().first()
        if existing_category:
            raise HTTPException(status_code=400, detail="Order item already exists.")

        new_category = CategoryModel(**category.dict())
        db.add(new_category)
        await db.commit()
        await db.refresh(new_category)
        return CategoryRead.model_validate(new_category)
    except Exception as e:
        logger.error(f"Error creating order item: {e}")
        raise HTTPException(status_code=500, detail="Error creating Order item.")


@router.put("/categories/{category_id}", response_model=CategoryRead, status_code=200)
async def update_Category(
    category_id: int, Category: CategoryRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Order exists
        query = select(CategoryModel).filter(CategoryModel.category_id == category_id)
        result = await db.execute(query)
        existing_category = result.scalars().first()

        if not existing_category:
            raise HTTPException(status_code=404, detail="Order item not found.")

        category_id_check = await db.execute(
            select(CategoryModel).filter(
                CategoryModel.category_id == category_id
            )
        )
        duplicate_category_id = category_id_check.scalars().first()

        if duplicate_category_id:
            raise HTTPException(
                status_code=400,
                detail=f"Order item with id '{Category.category_id}' already exists",
            )

        # Update Order
        for key, value in Category.model_dump(exclude_unset=True).items():
            setattr(existing_category, key, value)

        await db.commit()
        await db.refresh(existing_category)

        return CategoryRead.model_validate(existing_category)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating order: {e}")
        raise HTTPException(status_code=500, detail="Error updating Order.")


@router.delete("/categories/{category_id}", response_model={}, status_code=200)
async def delete_category(category_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order exists
        query = select(CategoryModel).filter(
            CategoryModel.category_id == category_id
        )
        result = await db.execute(query)
        existing_category = result.scalars().first()

        if not existing_category:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Delete with proper async session management
        await db.delete(existing_category)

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
        verify_query = select(CategoryModel).filter(
            CategoryModel.category_id == category_id,
            CategoryModel.category_id == category_id,
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Order - still exists after deletion",
            )

        return {"message": "Order deleted successfully", "category_id": category_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Order: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Order: {str(e)}"
        )
