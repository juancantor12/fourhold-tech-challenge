"""DB Model for the api ."""

from typing import List
from sqlalchemy import Column, Integer, String, Date, ForeignKey, Table
from sqlalchemy.orm import relationship
from src.db import Base


user_document = Table(
    "user_document",
    Base.metadata,
    Column("user_idx", ForeignKey("users.idx"), primary_key=True),
    Column(
        "document_idx",
        ForeignKey("documents.idx", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("role", String, nullable=False),
)


class Document(Base):
    """DB Models for the documents."""

    __tablename__ = "documents"

    idx = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=False, nullable=False)
    url = Column(String, unique=True, nullable=False)
    size = Column(String, unique=False, nullable=False)
    expiration_date = Column(Date)
    view_limit = Column(Integer, nullable=True)
    access_count = Column(Integer)
    users = relationship("User", secondary=user_document, back_populates="documents")

    def __init__(  # pylint: disable=R0913,R0917
        self,
        name: str,
        url: str,
        size: int,
        expiration_date: str,
        view_limit: int,
        access_count: int,
    ):
        self.name = name
        self.url = url
        self.size = size
        self.expiration_date = expiration_date
        self.view_limit = view_limit
        self.access_count = access_count

    def get_users(self) -> List[str]:
        """Gets all users that are related to this document."""
        return [user.name for user in self.users]

    def as_dict(self):
        """Convert the model to a dictionary"""
        return {
            "idx": self.idx,
            "name": self.name,
            "url": self.url,
            "size": self.size,
            "expiration_date": self.expiration_date,
            "view_limit": self.view_limit,
            "access_count": self.access_count,
            "users": self.get_users(),
        }


class User(Base):
    """DB Model for the users."""

    __tablename__ = "users"

    idx = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    documents = relationship(
        Document,
        secondary=user_document,
        back_populates="users",
        passive_deletes=True,
    )

    def __init__(self, name: str, password: str, documents: List[Document]):
        self.name = name
        self.documents = documents
        self.password = password

    def get_user_documents(self) -> List[str]:
        """Return all documents related to this user."""
        return [
            {d.name, d.url, d.size, d.expiration_date, d.view_limit, d.access_count}
            for d in self.documents
        ]

    def as_dict(self):
        """Convert the model to a dictionary"""
        return {
            "idx": self.idx,
            "name": self.name,
            "documents": self.get_user_documents(),
        }
