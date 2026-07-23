from sqlalchemy import Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.backend.app.db.base import Base

class Document(Base):
    __tablename__ = "documents"

    doc_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    doc_name: Mapped[str] = mapped_column(String)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.user_id"))
    content: Mapped[str] = mapped_column(Text)

    user: Mapped["User"] = relationship("User", back_populates="documents", lazy="selectin")
