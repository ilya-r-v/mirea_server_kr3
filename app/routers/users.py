from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import UserCreate, User, Token
from app.auth import (
    get_password_hash, authenticate_user, create_access_token,
    get_current_active_user, basic_auth, UserDB, role_required
)
from app.config import settings
from app.utils.rate_limit import limiter
from datetime import timedelta
import secrets

router = APIRouter(prefix="", tags=["users"])

@router.get("/basic-login")
async def basic_login(user: UserDB = Depends(basic_auth)):
    return {"message": "You got my secret, welcome"}

@router.post("/register", status_code=status.HTTP_201_CREATED)
@limiter.limit("1/minute")
async def register(request: Request, user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserDB).where(UserDB.username == user_data.username))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="User already exists")
    hashed = get_password_hash(user_data.password)
    new_user = UserDB(username=user_data.username, hashed_password=hashed, role="user")
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return {"message": "New user created"}

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login_for_access_token(request: Request, user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await authenticate_user(db, user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization failed",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/protected_resource")
async def protected_resource(current_user: UserDB = Depends(get_current_active_user)):
    return {"message": "Access granted"}

@router.get("/admin-only")
async def admin_only(user: UserDB = Depends(role_required(["admin"]))):
    return {"message": f"Hello Admin {user.username}"}

@router.get("/user-or-admin")
async def user_or_admin(user: UserDB = Depends(role_required(["user", "admin"]))):
    return {"message": f"Hello {user.username}, you have appropriate role"}

@router.get("/guest-read")
async def guest_read(user: UserDB = Depends(role_required(["guest", "user", "admin"]))):
    return {"message": "Read-only access granted"}