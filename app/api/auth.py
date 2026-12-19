
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import UserCreate, UserLogin, UserResponse, TokenResponse, PasswordResetRequest, PasswordResetConfirm
from app.models.user_db import UserDB
from app.models.password_reset_db import PasswordResetTokenDB
from app.services.auth_service import hash_password, verify_password, create_access_token
from app.utils.auth import get_current_user
from app.services.password_reset_service import (
    generate_reset_token,
    hash_reset_token,
    get_reset_token_expiry
)
from app.services.email_service import send_password_reset_email

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    existing_user = (
        db.query(UserDB)
        .filter(UserDB.email == user.email.lower())
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    new_user = UserDB(
        email=user.email.lower(),
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post(
    "/login",
    response_model=TokenResponse
)
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):
    existing_user = (
        db.query(UserDB)
        .filter(UserDB.email == user.email.lower())
        .first()
    )

    if (
        not existing_user
        or not verify_password(
            user.password,
            existing_user.hashed_password
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        data={"sub": str(existing_user.user_id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_account(
    current_user: UserDB = Depends(get_current_user)
):
    return current_user


@router.post("/forgot-password")
def forgot_password(
    request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    generic_response = {
        "message": (
            "If an account exists for this email, "
            "a password reset link will be sent."
        )
    }

    existing_user = (
        db.query(UserDB)
        .filter(UserDB.email == request.email.lower())
        .first()
    )

    import logging

    if not existing_user:
        logging.warning("Password reset: account not found")
        return generic_response

    logging.info("Password reset: account found")

    # Invalidate previously issued reset tokens.
    db.query(PasswordResetTokenDB).filter(
        PasswordResetTokenDB.user_id == existing_user.user_id,
        PasswordResetTokenDB.is_used.is_(False)
    ).update(
        {"is_used": True},
        synchronize_session=False
    )

    raw_token = generate_reset_token()

    reset_record = PasswordResetTokenDB(
        user_id=existing_user.user_id,
        token_hash=hash_reset_token(raw_token),
        expires_at=get_reset_token_expiry()
    )

    db.add(reset_record)
    db.commit()

    try:
        logging.info("Password reset: attempting SMTP delivery")
        send_password_reset_email(
            existing_user.email,
            raw_token
        )
        logging.info("Password reset: SMTP delivery completed")
    except Exception:
        # Do not leave a usable token when email delivery fails.
        reset_record.is_used = True
        db.commit()

        import logging
        logging.exception("Password reset email delivery failed")

    return generic_response


@router.post("/reset-password")
def reset_password(
    request: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    token_record = (
        db.query(PasswordResetTokenDB)
        .filter(
            PasswordResetTokenDB.token_hash
            == hash_reset_token(request.token),
            PasswordResetTokenDB.is_used.is_(False)
        )
        .first()
    )

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset link."
        )

    expiry = token_record.expires_at

    # SQLite may return a naive datetime even when timezone=True.
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if expiry <= datetime.now(timezone.utc):
        token_record.is_used = True
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset link."
        )

    user = (
        db.query(UserDB)
        .filter(UserDB.user_id == token_record.user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset link."
        )

    user.hashed_password = hash_password(request.new_password)

    # Make every outstanding reset link unusable.
    db.query(PasswordResetTokenDB).filter(
        PasswordResetTokenDB.user_id == user.user_id,
        PasswordResetTokenDB.is_used.is_(False)
    ).update(
        {"is_used": True},
        synchronize_session=False
    )

    db.commit()

    return {
        "message": "Your password has been reset successfully."
    }
