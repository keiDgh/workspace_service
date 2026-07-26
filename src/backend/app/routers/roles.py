from fastapi import Depends, APIRouter, HTTPException, status
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.backend.app.db.models import Role
from src.backend.app.db.session import get_async_db

from src.backend.app.schemas import RoleEdit, RoleResponse
from src.backend.app.security.jwt import CurrentUser

DBSession = Annotated[AsyncSession, Depends(get_async_db)]

router = APIRouter()

@router.get("", 
        response_model=list[RoleResponse], 
        status_code=status.HTTP_200_OK,
        summary="Get roles and their permissions", 
        description=""""
        Info:
    
    - Returns roles and their permissions (create, update, ..., delete_all, manage_roles)
        """
    )
async def get_roles(current_user: CurrentUser, db: DBSession):

    query = select(Role)
    role_permission = (await db.execute(query)).scalars().all()

    return role_permission


@router.patch("", 
        response_model=RoleResponse, 
        status_code=status.HTTP_200_OK, 
        summary="Change roles' permissions",   
        description="""
        Info:

    - Changing roles' permissiona is provided by 'manage_roles' permission

    - 'manage_roles' is a permission that is allowed for admins only
    
    - This permission cannot be changed
"""
    )
async def change_roles(current_user: CurrentUser, db: DBSession, to_update: RoleEdit):

    if current_user.role.manage_roles != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Altering permissions is not allowed"
        )

    query = select(Role).where(Role.role==to_update.role)
    role = (await db.execute(query)).scalars().first()

    if role.role not in ["viewer", "member", "manager", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="'role' field is not valid. Roles: viewer, member, manager, admin"
        )

    to_update=to_update.model_dump(exclude_unset=True)
    for key, value in to_update.items():
        setattr(role, key, value)

    db.add(role)
    await db.commit()
    await db.refresh(role)

    return role



    


    


    


    

    





