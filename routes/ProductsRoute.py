from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Products import Product as ProductModel, ProductCreate, ProductRead, ProductUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/products/{product_id}", response_model=ProductRead, status_code=200)
async def get_product(product_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(ProductModel).filter(ProductModel.product_id == product_id)
        result = await db.execute(query)
        product = result.scalars().first()

        if not product:
            raise HTTPException(status_code=404, detail="Order item not found.")

        return ProductRead.model_validate(product)
    except Exception as e:
        print(f"Error retrieving Order item: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving Order item.")


@router.post("/products/", response_model=ProductRead, status_code=201)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if order item already exists
        result = await db.execute(
            select(ProductModel).filter(ProductModel.product_id == product.product_id)
        )
        existing_product = result.scalars().first()
        if existing_product:
            raise HTTPException(status_code=400, detail="Order item already exists.")

        new_product = ProductModel(**product.dict())
        db.add(new_product)
        await db.commit()
        await db.refresh(new_product)
        return ProductRead.model_validate(new_product)
    except Exception as e:
        logger.error(f"Error creating order item: {e}")
        raise HTTPException(status_code=500, detail="Error creating Order item.")


@router.put("/products/{product_id}", response_model=ProductRead, status_code=200)
async def update_product(
    product_id: int, product: ProductRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Order exists
        query = select(ProductModel).filter(ProductModel.product_id == product_id)
        result = await db.execute(query)
        existing_product = result.scalars().first()

        if not existing_product:
            raise HTTPException(status_code=404, detail="Order item not found.")

        product_id_check = await db.execute(
            select(ProductModel).filter(
                ProductModel.product_id == product_id
            )
        )
        duplicate_product_id = product_id_check.scalars().first()

        if duplicate_product_id:
            raise HTTPException(
                status_code=400,
                detail=f"Order item with id '{product.product_id}' already exists",
            )

        # Update Order
        for key, value in product.model_dump(exclude_unset=True).items():
            setattr(existing_product, key, value)

        await db.commit()
        await db.refresh(existing_product)

        return ProductRead.model_validate(existing_product)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating order: {e}")
        raise HTTPException(status_code=500, detail="Error updating Order.")


@router.delete("/products/{product_id}", response_model={}, status_code=200)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Order exists
        query = select(ProductModel).filter(
            ProductModel.product_id == product_id
        )
        result = await db.execute(query)
        existing_product = result.scalars().first()

        if not existing_product:
            raise HTTPException(status_code=404, detail="Order not found.")

        # Delete with proper async session management
        await db.delete(existing_product)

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
        verify_query = select(ProductModel).filter(
            ProductModel.product_id == product_id,
            ProductModel.product_id == product_id,
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Order - still exists after deletion",
            )

        return {"message": "Order deleted successfully", "product_id": product_id, "product_id": product_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Order: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Order: {str(e)}"
        )
