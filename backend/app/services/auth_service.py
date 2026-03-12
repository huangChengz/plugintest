from sqlalchemy.orm import Session
from app.models.user import User
from app.models.organization import Organization
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from typing import Optional
from uuid import UUID

class AuthService:
    @staticmethod
    def register(db: Session, username: str, email: str, password: str, role: str, organization_id: Optional[str] = None) -> User:
        password_hash = get_password_hash(password)
        org_id = UUID(organization_id) if organization_id else None

        user = User(
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            organization_id=org_id
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def authenticate(db: Session, username: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def create_tokens(user: User) -> dict:
        token_data = {"sub": str(user.id), "username": user.username, "role": user.role}
        return {
            "access_token": create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "token_type": "bearer"
        }

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Optional[dict]:
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                return None
            return {"access_token": create_access_token({"sub": payload["sub"], "username": payload["username"], "role": payload["role"]})}
        except:
            return None
