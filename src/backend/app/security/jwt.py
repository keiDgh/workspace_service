from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.backend.app.settings.config import settings
from src.backend.app.db.session import get_async_db
from src.backend.app.db.models import User, Role
from src.backend.app.schemas import Token

from typing import Annotated
import jwt
from datetime import datetime, UTC, timedelta

from dataclasses import dataclass



DBSession = Annotated[AsyncSession, Depends(get_async_db)]

oauth2_password_bearer = OAuth2PasswordBearer(
    tokenUrl="/auth/token", 
    scheme_name="OAuth2PasswordBearer")

@dataclass(slots=True)
class AuthenticatedUser:
    user: User
    role: Role

def create_jwt(user_id): 
    payload = {
        "sub" : str(user_id),
        "exp" : datetime.now(UTC) + timedelta(minutes=settings.jwt_expire)
    }
    
    return jwt.encode(
        payload=payload, 
        key=settings.secret_key.get_secret_value(), 
        headers={"type" : "jwt", "alg" : settings.algorithm}
    )


def validate_jwt(token: str):

    try:
        to_decode = jwt.decode(
            jwt=token, 
            key=settings.secret_key.get_secret_value(), 
            algorithms=[settings.algorithm], 
            options={"verify_exp": True, "verify_signature": True}
        )
    except (jwt.InvalidSignatureError, jwt.InvalidAlgorithmError, jwt.ExpiredSignatureError):
        raise
    else:
        return to_decode.get("sub")


async def get_current_user(token: Annotated[str, Depends(oauth2_password_bearer)], db: DBSession):

    try:
        user_id = int(validate_jwt(token))

    except (jwt.InvalidSignatureError, jwt.InvalidAlgorithmError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid Access Token"
            )
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Access Token is expired"
            )
    
    except Exception as e: #logging
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail=f"Error occured while validating Access Token: {e}"
            )
    
    else:
        
        query = (
            select(User, Role).
            join(Role).
            where(User.user_id==user_id)
        )
        result = (await db.execute(query)).first()

        if result is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail=f"User with public_id: {user_id} is not authorized"
                )

        user, role = result

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )

        
        return AuthenticatedUser(user=user, role=role)
    
CurrentUser = Annotated[AuthenticatedUser, Depends(get_current_user)]
