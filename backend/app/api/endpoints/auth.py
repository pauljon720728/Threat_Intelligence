from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi.security import OAuth2PasswordRequestForm
import random
import string
from datetime import datetime, timedelta

from app.db.session import get_db
from app.models.user import User, Token, RoleEnum
from app.schemas.user import UserCreate, UserRead, TokenResponse, OTPVerify, PasswordReset
from app.core.security import get_password_hash, verify_password, create_access_token, create_refresh_token
from app.api.deps import get_current_user, get_current_active_user, RequireRole
from app.services.email import send_verification_email, send_password_reset_email
from app.core.config import settings

router = APIRouter()

def generate_otp(length=6):
    return ''.join(random.choices(string.digits, k=length))

@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == user_in.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_pwd = get_password_hash(user_in.password)
    user = User(
        email=user_in.email,
        hashed_password=hashed_pwd,
        full_name=user_in.full_name,
        role=RoleEnum.viewer
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    otp = generate_otp()
    otp_token = Token(
        token=otp,
        token_type="email_verification",
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)
    )
    db.add(otp_token)
    await db.commit()
    
    await send_verification_email(user.email, otp)
    
    return user

@router.post("/login", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == form_data.username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
        
    access_token = create_access_token(subject=user.id, role=user.role)
    refresh_token = create_refresh_token(subject=user.id)
    
    token_record = Token(
        token=refresh_token,
        token_type="refresh",
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    )
    db.add(token_record)
    await db.commit()
    
    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}

@router.post("/verify-email")
async def verify_email(data: OTPVerify, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == data.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    stmt_token = select(Token).where(
        Token.user_id == user.id,
        Token.token == data.otp,
        Token.token_type == "email_verification"
    )
    result_token = await db.execute(stmt_token)
    otp_record = result_token.scalar_one_or_none()
    
    if not otp_record or otp_record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    user.is_verified = True
    db.delete(otp_record)
    await db.commit()
    return {"msg": "Email verified successfully"}

@router.post("/forgot-password")
async def forgot_password(email: str, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        return {"msg": "If the email is registered, an OTP has been sent."}
        
    otp = generate_otp()
    otp_token = Token(
        token=otp,
        token_type="password_reset",
        user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(minutes=settings.OTP_EXPIRE_MINUTES)
    )
    db.add(otp_token)
    await db.commit()
    
    await send_password_reset_email(user.email, otp)
    return {"msg": "If the email is registered, an OTP has been sent."}

@router.post("/reset-password")
async def reset_password(data: PasswordReset, db: AsyncSession = Depends(get_db)):
    stmt = select(User).where(User.email == data.email)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    stmt_token = select(Token).where(
        Token.user_id == user.id,
        Token.token == data.otp,
        Token.token_type == "password_reset"
    )
    result_token = await db.execute(stmt_token)
    otp_record = result_token.scalar_one_or_none()
    
    if not otp_record or otp_record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
        
    user.hashed_password = get_password_hash(data.new_password)
    db.delete(otp_record)
    
    # Delete all other refresh tokens for security
    stmt_del = select(Token).where(Token.user_id == user.id, Token.token_type == "refresh")
    res_del = await db.execute(stmt_del)
    for t in res_del.scalars():
        db.delete(t)
        
    await db.commit()
    return {"msg": "Password reset successfully"}

@router.post("/refresh")
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    stmt = select(Token).where(Token.token == refresh_token, Token.token_type == "refresh")
    result = await db.execute(stmt)
    token_record = result.scalar_one_or_none()
    
    if not token_record or token_record.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
        
    stmt_user = select(User).where(User.id == token_record.user_id)
    res_user = await db.execute(stmt_user)
    user = res_user.scalar_one_or_none()
    
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not active")
        
    new_access_token = create_access_token(subject=user.id, role=user.role)
    return {"access_token": new_access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserRead)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

# Example of role-based route
@router.get("/admin-only")
async def read_admin_data(current_user: User = Depends(RequireRole([RoleEnum.admin]))):
    return {"msg": "Hello Admin"}
