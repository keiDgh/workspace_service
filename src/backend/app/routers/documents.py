from fastapi import Depends, APIRouter, HTTPException, status
from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.backend.app.db.models import Document, Role
from src.backend.app.db.session import get_async_db

from src.backend.app.schemas import DocumentResponse, DocumentEdit, DocumentCreate
from src.backend.app.security.jwt import CurrentUser

DBSession = Annotated[AsyncSession, Depends(get_async_db)]

router = APIRouter()

@router.get("", response_model=list[DocumentResponse], status_code=status.HTTP_200_OK)
async def get_documents(current_user: CurrentUser, db: DBSession):

    query = select(Document)
    documents = (await db.execute(query)).scalars().all()

    return documents

@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def get_documents(current_user: CurrentUser, db: DBSession, to_create: DocumentCreate):

    if not current_user.role.create:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Creating documents is forbidden"
        )

    document = Document(doc_name=to_create.doc_name, content=to_create.content)

    return document

@router.patch("/{doc_id}", response_model=DocumentResponse, status_code=status.HTTP_200_OK)
async def get_documents(doc_id: int, current_user: CurrentUser, db: DBSession, to_update: DocumentEdit):

    query = select(Document).where(Document.doc_id==doc_id)
    document = (await db.execute(query)).scalars().first()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Document with id {doc_id} was not found"
        )

    owner_id = document.doc_id

    if current_user.user.user_id == owner_id and current_user.role.update != True and current_user.role.update_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Updating your own documents is not allowed"
        )

    if current_user.user_id != owner_id and role.update != True and role.update_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Updating others documents is not allowed"
        )

    to_update = to_update.model_dump(exclude_unset=True)
    for key, value in to_update.items():
        setattr(document, key, value)

    db.add(document)
    await db.commit()
    db.refresh(document)
    return document


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def get_documents(doc_id: int, current_user: CurrentUser, db: DBSession):

    query = select(Document).where(Document.doc_id==doc_id)
    document = (await db.execute(query)).scalars().first()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Document with id {doc_id} was not found"
        )

    owner_id = document.user_id

    query = select(Role).where(Role.role_id==current_user.role_id)
    role = (await db.execute(query)).scalars().first()

    if current_user.user_id == owner_id and role.delete != True and role.delete_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Deleting your own documents is not allowed"
        )

    if current_user.user_id != owner_id and role.delete != True and role.delete_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Deleting others documents is not allowed"
        )

    db.delete(document)
    await db.commit()