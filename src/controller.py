"""Controller for the Role model."""

from datetime import datetime, timedelta
import os
from typing import List
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from sqlalchemy import select, insert, update, delete
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Request
from src.models import User, Document, user_document
from src.db import Database


class Controller:
    """Does."""

    def __init__(self):
        self.db = Database()
        self.pwd_context = CryptContext(schemes=["bcrypt"])
        # should come from env infra
        self.api_key = "123"
        self.jwt_algorithm = "HS256"
        # secrets.token_bytes(32)
        self.encryption_key = b"\x1aos$K\x00\x8c_\x90;\xc5E\xf7Zf7\xd8\x80\x16\xb2\x82\xb5\x91x\xe2P\xf57\xc4\x1bg\xac"
        self.encryption_iv = b"PV\xa1\xdf\x90\x90\xd7\xc2Zj@\x96\xca\xc0\xd2\xb6"  # secrets.token_bytes(16)

    def create_tables(self) -> bool:
        """Does."""
        self.db.create_all_tables()

        users = [
            User(
                name="jhondoe", password=self.pwd_context.hash("jhondoe"), documents=[]
            ),
            User(
                name="janedoe", password=self.pwd_context.hash("janedoe"), documents=[]
            ),
            User(
                name="richardbloggs",
                password=self.pwd_context.hash("richardbloggs"),
                documents=[],
            ),
        ]
        self.db.session.add_all(users)
        self.db.session.commit()

        return True

    def login(self, data: dict) -> str:
        """Does."""
        db = Database()
        user = db.session.query(User).filter(User.name == data["name"]).first()
        if not user or not self.pwd_context.verify(data["password"], user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
        expiration = datetime.utcnow() + timedelta(30)
        token_data = {
            "idx": user.idx,
            "username": user.name,
            "expiration": expiration.strftime("%Y-%m-%d %H:%M:%S"),
        }
        token = jwt.encode(token_data, self.api_key, algorithm=self.jwt_algorithm)
        return token

    def verify_token(self, request: Request) -> dict:
        """Does."""
        token = request.headers.get("authorization")
        try:
            payload = jwt.decode(token, self.api_key, algorithms=[self.jwt_algorithm])
            return payload
        except jwt.PyJWTError as error:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            ) from error

    def get_documents(self, user_id: int) -> List[dict]:
        """Does."""
        stmt = (
            select(Document)
            .join(user_document, Document.idx == user_document.c.document_idx)
            .where(
                user_document.c.user_idx == user_id,
                user_document.c.role == "owner",
            )
        )
        result = self.db.session.scalars(stmt).all()
        own_documents = [doc.as_dict() for doc in result]
        stmt = (
            select(Document)
            .join(user_document, Document.idx == user_document.c.document_idx)
            .where(
                user_document.c.user_idx == user_id,
                user_document.c.role == "recipient",
                Document.access_count < Document.view_limit,
                Document.expiration_date >= datetime.now().strftime("%Y-%m-%d"),
            )
        )
        result = self.db.session.scalars(stmt).all()
        shared_with_me = [doc.as_dict() for doc in result]
        return {"owned_documents": own_documents, "shared_with_me": shared_with_me}

    def get_file_content(self, document_id, user_id):
        """Does."""
        stmt = (
            select(Document)
            .join(user_document, Document.idx == user_document.c.document_idx)
            .where(
                Document.idx == document_id,
                user_document.c.user_idx == user_id,
            )
        )
        document = self.db.session.scalar(stmt)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Document not found"
            )
        if not os.path.isfile(document.url):
            raise HTTPException(status_code=500, detail="File not found")
        # Check for deletion
        # expiration = datetime.strptime(document.expiration_date, "%Y-%m-%d").date()
        if (
            document.view_limit is not -1
            and document.access_count >= document.view_limit
        ) or document.expiration_date < datetime.now().date():
            try:
                os.remove(document.url)
            except FileNotFoundError:
                pass
            self.db.session.execute(
                delete(user_document).where(user_document.c.document_idx == document_id)
            )
            self.db.session.execute(delete(Document).where(Document.idx == document_id))
            self.db.session.commit()
            raise HTTPException(
                status_code=403, detail="Document expired or view limit reached"
            )

        with open(document.url, "rb") as f:
            file_data = f.read()
            iv = file_data[:16]
            encrypted_data = file_data[16:]
        cipher = Cipher(
            algorithms.AES(self.encryption_key),
            modes.CBC(iv),
            backend=default_backend(),
        )
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(encrypted_data) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        content = unpadder.update(padded_data) + unpadder.finalize()
        content = content.decode("utf-8")

        stmt = (
            update(Document)
            .where(Document.idx == document_id)
            .values(access_count=document.access_count + 1)
        )
        self.db.session.execute(stmt)
        self.db.session.commit()
        return content

    def upload_file(  # pylint: disable=R0913,R0917,R0914
        self,
        user_data: dict,
        filename: str,
        file_content: str,
        users: List[int],
        expiration_date: str,
        view_limit: int = -1,
    ) -> bool:
        """Does."""
        cipher = Cipher(
            algorithms.AES(self.encryption_key),
            modes.CBC(self.encryption_iv),
            backend=default_backend(),
        )
        encryptor = cipher.encryptor()
        file_bytes = file_content.encode("utf-8")
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(file_bytes) + padder.finalize()
        encrypted_data = encryptor.update(padded_data) + encryptor.finalize()
        upload_dir = os.path.join(os.getcwd(), "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, filename)
        with open(file_path, "wb") as f:
            f.write(self.encryption_iv + encrypted_data)

        file_size = os.path.getsize(file_path)
        document = Document(
            name=filename,
            url=file_path,
            size=file_size,
            expiration_date=(
                datetime.strptime(expiration_date, "%Y-%m-%d").date()
                if expiration_date
                else None
            ),
            view_limit=view_limit,
            access_count=0,
        )
        self.db.session.add(document)
        self.db.session.flush()
        # Document-user associations
        owner = {
            "user_idx": user_data["idx"],
            "document_idx": document.idx,
            "role": "owner",
        }
        self.db.session.execute(insert(user_document).values(**owner))

        recipients = [
            {"user_idx": user_id, "document_idx": document.idx, "role": "recipient"}
            for user_id in users
        ]
        if recipients:
            self.db.session.execute(insert(user_document), recipients)
        try:
            self.db.session.commit()
            return True
        except Exception as error:
            raise HTTPException(
                status_code=500, detail="Insertion to the database failed."
            ) from error
