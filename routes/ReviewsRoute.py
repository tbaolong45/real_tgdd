from fastapi import APIRouter, HTTPException, Depends
from database import get_db
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.Reviews import Review as ReviewModel, ReviewCreate, ReviewRead, ReviewUpdate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/reviews/{review_id}", response_model=ReviewRead, status_code=200)
async def get_Review(review_id: int, db: AsyncSession = Depends(get_db)):
    try:
        query = select(ReviewModel).filter(ReviewModel.review_id == review_id)
        result = await db.execute(query)
        review = result.scalars().first()

        if not review:
            raise HTTPException(status_code=404, detail="review not found.")

        return ReviewRead.model_validate(review)
    except Exception as e:
        print(f"Error retrieving review: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving review.")


@router.post("/reviews/", response_model=ReviewRead, status_code=201)
async def create_review(review: ReviewCreate, db: AsyncSession = Depends(get_db)):
    try:
        # Check if review already exists
        result = await db.execute(
            select(ReviewModel).filter(
                ReviewModel.review_id == review.review_id
            )
        )
        existing_review = result.scalars().first()
        if existing_review:
            raise HTTPException(status_code=400, detail="review already exists.")

        new_review = ReviewModel(**review.dict())
        db.add(new_review)
        await db.commit()
        await db.refresh(new_review)
        return ReviewRead.model_validate(new_review)
    except Exception as e:
        logger.error(f"Error creating Review: {e}")
        raise HTTPException(status_code=500, detail="Error creating Review.")


@router.put("/reviews/{review_id}", response_model=ReviewRead, status_code=200)
async def update_review(
    review_id: int, review: ReviewRead, db: AsyncSession = Depends(get_db)
):
    try:
        # Check if Review exists
        query = select(ReviewModel).filter(ReviewModel.review_id == review_id)
        result = await db.execute(query)
        existing_review = result.scalars().first()

        if not existing_review:
            raise HTTPException(status_code=404, detail="Review not found.")

        # Check if new Review name already exists (excluding current Review)
        review_id_check = await db.execute(
            select(ReviewModel).filter(
                ReviewModel.review_id == review_id,
            )
        )
        duplicate_review_id = review_id_check.scalars().first()

        if duplicate_review_id:
            raise HTTPException(
                status_code=400,
                detail=f"Review with id '{review.review_id}' already exists",
            )

        # Update Review
        for key, value in review.model_dump(exclude_unset=True).items():
            setattr(existing_review, key, value)

        await db.commit()
        await db.refresh(existing_review)

        return ReviewRead.model_validate(existing_review)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating Review: {e}")
        raise HTTPException(status_code=500, detail="Error updating Review.")


@router.delete("/reviews/{review_id}", response_model={}, status_code=200)
async def delete_review(review_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if Review exists
        query = select(ReviewModel).filter(ReviewModel.review_id == review_id)
        result = await db.execute(query)
        existing_review = result.scalars().first()

        if not existing_review:
            raise HTTPException(status_code=404, detail="Review not found.")

        # Delete with proper async session management
        await db.delete(existing_review)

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
        verify_query = select(ReviewModel).filter(
            ReviewModel.review_id == review_id
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete Review - still exists after deletion",
            )

        return {"message": "Review deleted successfully", "Review_id": review_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting Review: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting Review: {str(e)}"
        )
