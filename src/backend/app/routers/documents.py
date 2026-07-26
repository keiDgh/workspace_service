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

@router.get("", 
        response_model=list[DocumentResponse], 
        status_code=status.HTTP_200_OK, 
        summary="Get all the documents in workspace", 
        description="""
        Info:

    - Returns list of documents and their data: doc_id, doc_name, content, user_id (its owner)
    """)
async def get_documents(current_user: CurrentUser, db: DBSession):

    query = select(Document)
    documents = (await db.execute(query)).scalars().all()

    return documents

@router.post("", 
        response_model=DocumentResponse, 
        status_code=status.HTTP_201_CREATED, 
        summary="Create a document", 
        description="""
        Info:
    
    - Creates and returns a document's data: doc_id, doc_name, content, user_id (its owner)

    - Creating documents is provided by 'create' permission
    
    - By default permission 'create' is possessed by roles: member, manager, admin
    """)
async def create_documents(current_user: CurrentUser, db: DBSession, to_create: DocumentCreate):

    if not current_user.role.create:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Creating documents is forbidden"
        )

    document = Document(doc_name=to_create.doc_name, content=to_create.content, user_id=current_user.user.user_id)

    db.add(document)
    await db.commit()
    await db.refresh(document)

    return document

@router.patch("/{doc_id}", 
        response_model=DocumentResponse, 
        status_code=status.HTTP_200_OK,
        summary="Update documents data", 
        description="""
        Info:
    
    - Updates and returns document's data: doc_id, doc_name, content, user_id (its owner)

    - Updating documents is provided by 'update' and 'update_all' permissions

    - By default permission 'update' is possessed by roles: member, manager, admin. It allows them to update their documents

    - Roles (by default manager, admin) have 'update_all' permission which allows them to change any document
    """)
async def update_documents(doc_id: int, current_user: CurrentUser, db: DBSession, to_update: DocumentEdit):

    query = select(Document).where(Document.doc_id==doc_id)
    document = (await db.execute(query)).scalars().first()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Document with id {doc_id} was not found"
        )

    owner_id = document.user_id

    if current_user.user.user_id == owner_id and current_user.role.update != True and current_user.role.update_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Updating your own documents is not allowed"
        )

    if current_user.user.user_id != owner_id and current_user.role.update_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail=f"Updating others documents is not allowed"
        )

    to_update = to_update.model_dump(exclude_unset=True)
    for key, value in to_update.items():
        setattr(document, key, value)

    db.add(document)
    await db.commit()
    await db.refresh(document)

    return document


@router.delete(
        "/{doc_id}", 
        status_code=status.HTTP_204_NO_CONTENT,
        summary="Delete a document",
        description="""
        Info:
    
    - Deletes and returns 204 status code

    - Deleting documents is provided by 'delete' and 'delete_all' permissions

    - By default permission 'delete' is possessed by roles: member, manager, admin. It allows them to delete their documents

    - Roles (by default manager, admin) have 'delete_all' permission which allows them to delete any document
    """)
async def delete_documents(doc_id: int, current_user: CurrentUser, db: DBSession):

    query = select(Document).where(Document.doc_id==doc_id)
    document = (await db.execute(query)).scalars().first()

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Document with id {doc_id} was not found"
        )

    owner_id = document.user_id

    query = select(Role).where(Role.role_id==current_user.user.role_id)
    role = (await db.execute(query)).scalars().first()

    if current_user.user.user_id == owner_id and current_user.role.delete != True and current_user.role.delete_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Deleting your own documents is not allowed"
        )

    if current_user.user.user_id != owner_id and current_user.role.delete_all != True:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Deleting others documents is not allowed"
        )

    await db.delete(document)
    await db.commit()