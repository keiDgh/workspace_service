from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

class Token(BaseModel):
    access_token: str
    token_type: str


class UserBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class UserEdit(UserBase):
    name: str | None 
    email: EmailStr | None
    password: str | None

class UserEditRole(UserBase):
    role: str

class UserResponsePublic(UserBase):
    user_id: int
    name: str
    role: str

class UserResponsePrivate(UserBase):
    user_id: int
    name: str
    email: EmailStr
    role: str



class AuthBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class UserRegister(AuthBase):
    name: str = Field(pattern=r"^[A-Za-z]+$")
    email: EmailStr
    password_first: str
    password_second: str

class UserLogin(AuthBase):
    email: EmailStr
    password: str


class DocumentBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class DocumentResponse(DocumentBase):
    doc_id: int
    doc_name: str
    content: str
    user_id: int

class DocumentEdit(DocumentBase):
    doc_name: str | None = None
    content: str | None = None

class DocumentCreate(DocumentBase):
    doc_name: str | None = None
    content: str | None = None


class PermissionBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class RoleResponse(PermissionBase):
    role: str 
    create: bool 
    update: bool
    delete: bool 
    update_all: bool 
    delete_all: bool 

class RoleEdit(PermissionBase):
    role: str = "member"
    create: bool = True
    update: bool = True
    delete: bool = True
    update_all: bool = False
    delete_all: bool = False




