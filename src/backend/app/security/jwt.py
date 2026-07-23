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


DBSession = Annotated[AsyncSession, Depends(get_async_db)]

oauth2_password_bearer = OAuth2PasswordBearer(
    tokenUrl="/auth/token", 
    scheme_name="OAuth2PasswordBearer")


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
    
    # except Exception as e: #logging
    #     print(e)
    #     raise HTTPException(
    #         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
    #         detail="Error occured while validating Access Token"
    #         )
    
    else:
        
        query = select(User).where(User.user_id==user_id)
        user = (await db.execute(query)).scalars().first()

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail=f"User with public_id: {user_id} is not authorized"
                )
        
        return user
    
CurrentUser = Annotated[User, Depends(get_current_user)]
