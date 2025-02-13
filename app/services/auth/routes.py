from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...db.session import get_db
from ...services.auth import models, schemas
from ...core.security import create_access_token, get_password_hash, verify_password
from ...core.email_utils import send_verification_email
from datetime import timedelta
from ...core.config import settings
from ...core.logging import logger
import random
import string

router = APIRouter()

def generate_verification_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

@router.post("/register", response_model=schemas.VerificationResponse)
async def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    logger.info(f"Attempting to register user with email: {user.email}")
    db_user = db.query(models.User).filter(
        (models.User.email == user.email) |
        (models.User.phone == user.phone) |
        (models.User.telegram == user.telegram)
    ).first()
    if db_user:
        if db_user.email == user.email:
            logger.warning(f"Registration failed: Email {user.email} already registered")
            raise HTTPException(status_code=400, detail="Email already registered")
        if db_user.phone == user.phone:
            logger.warning(f"Registration failed: Phone {user.phone} already registered")
            raise HTTPException(status_code=400, detail="Phone already registered")
        if db_user.telegram == user.telegram:
            logger.warning(f"Registration failed: Telegram {user.telegram} already registered")
            raise HTTPException(status_code=400, detail="Telegram already registered")
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
        first_name=user.first_name,
        last_name=user.last_name,
        middle_name=user.middle_name,
        phone=user.phone,
        email=user.email,
        telegram=user.telegram,
        hashed_password=hashed_password,
        is_verified=False
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    verification_code = generate_verification_code()
    db_verification_code = models.VerificationCode(
        code=verification_code,
        user_id=db_user.id
    )
    db.add(db_verification_code)
    db.commit()
    
    # Отправка верификационного email
    send_verification_email(user.email, verification_code)
    logger.info(f"Verification email sent to {user.email}")
    
    return {"detail": "Verification email sent"}

@router.post("/confirm-email", response_model=schemas.Token)
async def confirm_email(confirm: schemas.UserConfirm, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == confirm.email).first()
    if not db_user:
        logger.warning(f"Email confirmation failed: user with email {confirm.email} not found")
        raise HTTPException(status_code=400, detail="User not found")
    
    db_verification_code = db.query(models.VerificationCode).filter(
        models.VerificationCode.user_id == db_user.id,
        models.VerificationCode.code == confirm.code
    ).first()
    if not db_verification_code:
        logger.warning(f"Email confirmation failed: invalid code for email {confirm.email}")
        raise HTTPException(status_code=400, detail="Invalid verification code")
    
    db_user.is_verified = True
    db.commit()
    db.refresh(db_user)
    
    db.delete(db_verification_code)
    db.commit()
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    logger.info(f"User email confirmed successfully: {db_user.email}")
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=schemas.Token)
async def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    logger.info(f"Attempting to login user with email: {user.email}")
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user:
        logger.warning(f"Login failed: Invalid credentials for email {user.email}")
        raise HTTPException(status_code=400, detail="Invalid email or password")
    if not verify_password(user.password, db_user.hashed_password):
        logger.warning(f"Login failed: Invalid credentials for email {user.email}")
        raise HTTPException(status_code=400, detail="Invalid email or password")
    if not db_user.is_verified:
        logger.warning(f"Login failed: Email {user.email} not verified")
        raise HTTPException(status_code=400, detail="Email not verified")
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": db_user.email}, expires_delta=access_token_expires
    )
    logger.info(f"User logged in successfully: {user.email}")
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/forgot-password")
def forgot_password(reset: schemas.PasswordReset, db: Session = Depends(get_db)):
    logger.info(f"Password reset requested for email: {reset.email}")
    try:
        reset_dict = reset.dict()
        logger.info(f"Received data: {{'email': '{reset.email}', 'new_password': '***', 'confirm_password': '***'}}")
    except Exception as e:
        logger.error(f"Error converting reset data to dict: {e}")
        raise HTTPException(status_code=400, detail="Invalid data format")

    if reset.new_password != reset.confirm_password:
        logger.warning(f"Password reset failed: Passwords do not match for email {reset.email}")
        raise HTTPException(status_code=400, detail="Passwords do not match")

    db_user = db.query(models.User).filter(models.User.email == reset.email).first()
    if not db_user:
        logger.warning(f"Password reset failed: user with email {reset.email} not found")
        raise HTTPException(status_code=400, detail="User not found")

    new_hashed_password = get_password_hash(reset.new_password)
    db_user.hashed_password = new_hashed_password
    db.commit()
