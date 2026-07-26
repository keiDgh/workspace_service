from fastapi import Depends, APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.backend.app.db.models import User
from src.backend.app.db.session import get_async_db
from src.backend.app.security.jwt import create_jwt

import argon2

from src.backend.app.schemas import UserRegister, Token, UserLogin

DBSession = Annotated[AsyncSession, Depends(get_async_db)]

ph = argon2.PasswordHasher()

router = APIRouter()

@router.post(
        "/register", 
        response_model=Token, 
        status_code=status.HTTP_201_CREATED, 
        summary="Register user", 
        description="""
        Info:
    
    - Creates a new user account
    
    - Field 'email' is unique

    - password is hashed before storing in DB
    """)
async def register_user(users_input: UserRegister, db: DBSession):
    
    query = select(User).where(User.email==users_input.email)
    result = (await db.execute(query)).scalar_one_or_none() #1 None

    if result:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail=f"User with email {users_input.email} already registered"
            )

    if users_input.password_first != users_input.password_second:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Passwords are not the same"
            )

    raw_password=users_input.password_first
    password_hash = ph.hash(raw_password)
    user = User(name=users_input.name, email=users_input.email, password_hash=password_hash, role_id=1)

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return Token(access_token=create_jwt(user_id=str(user.user_id)), token_type="bearer")


@router.post(
        "/login", 
        response_model=Token, 
        status_code=status.HTTP_200_OK, 
        summary="Authenticates a user", 
        description="""
        Info:
    
    - Authenticates the user using password and unique 'email' field

    - Returns JWT access token
    """)
async def login_user(users_input: UserLogin, db: DBSession):

    query = select(User).where(User.email==users_input.email)
    user = (await db.execute(query)).scalars().first() #1 None

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail=f"User with email {users_input.email} doesn't exist"
            )
    
    password_hash = user.password_hash
    raw_password = users_input.password

    try:
        ph.verify(hash=password_hash, password=raw_password)

    except argon2.exceptions.VerifyMismatchError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Incorrect password"
            )
    
    except argon2.exceptions.InvalidHashError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Hash is invalid"
            )

    user.is_active=True
    db.add(user)
    await db.commit()
    
    return Token(access_token=create_jwt(user_id=str(user.user_id)), token_type="bearer")


@router.post(
        "/token", 
        response_model=Token, 
        summary="Oauth2 token endpoint", 
        description="""
        Info: 

    - Authenticates the user with email and password. 

    - Used by Swagger and other OAuth2 clients to fetch a JWT  

    - The email must be unique
    
    - Returns JWT access token
        """)
async def get_token(db: DBSession, oauth2 : Annotated[OAuth2PasswordRequestForm, Depends()]):

    query = select(User).where(User.email==oauth2.username)
    user = (await db.execute(query)).scalars().first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail=f"User with email {oauth2.username} doesn't exist"
            ) 
    
    password_hash = user.password_hash
    raw_password = oauth2.password

    try:
        ph.verify(hash=password_hash, password=raw_password)

    except argon2.exceptions.VerifyMismatchError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Incorrect password"
            )
    
    except argon2.exceptions.InvalidHashError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Hash is invalid"
            )

    user.is_active=True
    db.add(user)
    await db.commit()
    
    return Token(access_token=create_jwt(user_id=str(user.user_id)), token_type="bearer")

    
