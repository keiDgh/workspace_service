from sqlalchemy import Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.backend.app.db.base import Base

class Role(Base):
    __tablename__ = "roles"

    role_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role: Mapped[str] = mapped_column(String, unique=True)
    create: Mapped[bool] = mapped_column(Boolean)
    update: Mapped[bool] = mapped_column(Boolean)
    delete: Mapped[bool] = mapped_column(Boolean)
    update_all: Mapped[bool] = mapped_column(Boolean)
    delete_all: Mapped[bool] = mapped_column(Boolean)
    manage_roles: Mapped[bool] = mapped_column(Boolean)