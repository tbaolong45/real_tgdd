from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.Users import User as UserModel, UserCreate, UserRead, UserUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

router = APIRouter()

@router.post("/users/", response_model=list[UserRead], status_code=200)
async def get_users(db: AsyncSession = Depends(get_db)):
    try:
        query = select(UserModel)
        result = await db.execute(query)
        users = result.scalars().all()

        if not users:
            return []

        return [UserRead.model_validate(user) for user in users]
    except Exception as e:
        print(f"Error retrieving users: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving users.")


@router.get("/users/{user_id}", response_model=UserRead, status_code=200)
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(select(UserModel).where(UserModel.user_id == user_id))
        user = result.scalars().first()
        

        if not user:
            raise HTTPException(status_code=404, detail="User not found.")

        return UserRead.model_validate(user)
    except Exception as e:
        print(f"Error retrieving user: {e}")
        raise HTTPException(status_code=500, detail="Error retrieving user.")



@router.put("/users/{user_id}", response_model=UserRead,status_code=200)
async def update_user(
    user_id: int, user: UserRead, db: AsyncSession = Depends(get_db)
):
    try:
        query = select(UserModel).filter(UserModel.user_id == user_id)
        result = await db.execute(query)
        existing_user = result.scalars().first()

        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found.")

        # Check if new category name already exists (excluding current category)
        name_check = await db.execute(
            select(UserModel).filter(
                UserModel.name == user.name,
                UserModel.user_id != user_id,
            )
        )
        duplicate_name = name_check.scalars().first()

        if duplicate_name:
            raise HTTPException(
                status_code=400,
                detail=f"Category with name '{user.name}' already exists",
            )

        # Update category
        for key, value in user.model_dump(exclude_unset=True).items():
            setattr(existing_user, key, value)

        await db.commit()
        await db.refresh(existing_user)

        return UserRead.model_validate(existing_user)
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error updating category: {e}")
        raise HTTPException(status_code=500, detail="Error updating category.")

@router.delete("/users/{user_id}", response_model={}, status_code=200)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    try:
        # Check if category exists
        query = select(UserModel).filter(UserModel.user_id == user_id)
        result = await db.execute(query)
        existing_user = result.scalars().first()

        if not existing_user:
            raise HTTPException(status_code=404, detail="User not found.")

        # Delete with proper async session management
        await db.delete(existing_user)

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
        verify_query = select(UserModel).filter(
            UserModel.user_id == user_id
        )
        verify_result = await db.execute(verify_query)
        if verify_result.scalars().first():
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Failed to delete user - still exists after deletion",
            )

        return {"message": "User deleted successfully", "user_id": user_id}

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        print(f"Error deleting user: {e}")
        raise HTTPException(
            status_code=500, detail=f"Error deleting user: {str(e)}"
        )