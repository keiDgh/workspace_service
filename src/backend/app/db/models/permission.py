from sqlalchemy import Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.backend.app.db.base import Base

class Permission(Base):
    __tablename__ = "permissions"

    role_id: Mapped[int] = mapped_column(Integer, ForeignKey("roles.role_id"), primary_key=True)
    create: Mapped[bool] = mapped_column(Boolean)
    update: Mapped[bool] = mapped_column(Boolean)
    delete: Mapped[bool] = mapped_column(Boolean)
    update_all: Mapped[bool] = mapped_column(Boolean)
    delete_all: Mapped[bool] = mapped_column(Boolean)
    manage_roles: Mapped[bool] = mapped_column(Boolean)

    role: Mapped["Role"] = relationship("Role", back_populates="permissions", )