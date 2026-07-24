from fastapi import Depends, APIRouter, HTTPException, status, Query
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from src.backend.app.db.models import User, Role
from src.backend.app.db.session import get_async_db

from src.backend.app.schemas import UserResponsePublic, UserResponsePrivate, Token, UserEdit, UserEditRole
from src.backend.app.security.jwt import CurrentUser

DBSession = Annotated[AsyncSession, Depends(get_async_db)]

router = APIRouter()

@router.get("", response_model=list[UserResponsePublic])
async def get_users(db: DBSession, current_user: CurrentUser):
    
    query = (
        select(User, Role.role).
        join(Role).
        order_by(User.name)
    )
    users = (await db.execute(query)).all()

    result = []
    for user, role in users:
        UserResponsePublic(
            user_id=user.user_id, 
            name=user.name, 
            role=role
        )
    return result

    
@router.get("/me", response_model=UserResponsePrivate, status_code=status.HTTP_200_OK)
async def get_current_user(current_user: CurrentUser, db: DBSession):

    return UserResponsePrivate(
        user_id=current_user.user.user_id, 
        name=current_user.user.name,
        email=current_user.user.email, 
        role=current_user.role.role
    )


@router.patch("/me", response_model=UserResponsePrivate, status_code=status.HTTP_200_OK)
async def update_user(
    current_user: CurrentUser, 
    db: DBSession, 
    to_update: UserEdit
):

    to_update = to_update.model_dump(exclude_unset=True)
    for field, value in to_update.items():
        setattr(current_user, field, value)

    db.add(current_user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail=f"Email {to_update.email} is taken by another user"
        )
    
    await db.refresh(current_user)

    query = select(Role).where(Role.role_id==current_user.role_id)
    role = (await db.execute(query)).scalars().first()

    return UserResponsePrivate(
        user_id=current_user.user.user_id, 
        name=current_user.user.name,
        email=current_user.user.email, 
        role=role.role
    )

@router.patch("/{user_id}", response_model=UserResponsePublic, status_code=status.HTTP_200_OK)
async def change_users_role(
    current_user: CurrentUser, 
    db: DBSession, 
    to_update: UserEditRole, 
    user_id: int
):

    if current_user.role.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Changing users roles is allowed for admins only"
        )

    query = (
            select(User).
            where(User.user_id==user_id)
        )
    user = (await db.execute(query)).scalars().first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"User with id {user_id} was not found"
        )

    query = (
            select(Role).
            where(Role.role==to_update.role)
        )
    role = (await db.execute(query)).scalars().first()

    user.role_id = role.role_id
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return UserResponsePublic(
        user_id=user.user_id, 
        name=user.name, 
        role=role.role
    )

@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(current_user: CurrentUser, db: DBSession):

    current_user.user.is_active=False

    db.add(current_user)
    await db.commit()