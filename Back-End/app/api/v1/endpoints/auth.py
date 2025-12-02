from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.notify import verify_email_otp, send_email, create_reset_token, verify_reset_token

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import (
    verify_password,
    create_access_token,
    get_password_hash,
    OAuth2PasswordRequestForm,
)
from app.db.models import User
from app.api.v1.request_models import EmailVerifyRequest, NewPasswordRequest
from app.api.v1.response_models import TokenResponse

router = APIRouter()

# Dependency to provide the PostgresQueries instance
def get_postgres_queries(session: Session = Depends(get_session)):
    return PostgresQueries(session)

# Token endpoint
@router.post("/token", response_model=TokenResponse)
def token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Authenticate user and return a JWT token.
    """
    # Fetch user from the database by username
    user = db.get_by_column(User, User.username, form_data.username, all=False)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )
    
    # Verify the password
    if not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid  password",
        )

    # Generate JWT token
    token_payload = {
        "id": str(user.id),
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
    }
    token = create_access_token(token_payload)
    return {"access_token": token, "token_type": "bearer"}

@router.post("/forgot-password")
def forgot_password(email: str, db: PostgresQueries = Depends(get_postgres_queries)):
    print(db.list_all(User))
    user = db.get_by_column(User, User.email, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    token = create_reset_token(email)
    reset_link = f"/reset-password?token={token}"

    send_email(email, "Reset Your Password", f"Click here to reset your password: {reset_link}")

    return {
        "status": True,
        "message": "Email sent successfully",
        "token": token
    }

# Route for changing password
@router.post("/reset-password")
def change_password(
    token: str, request: NewPasswordRequest, db: PostgresQueries = Depends(get_postgres_queries)
):
    """
    Change the password of an existing user.
    """

    verification = verify_reset_token(token)

    if request.new_password is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password is required.",
        )

    if not verification["status"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=verification["message"],
        )

    email = verification["email"]

    if email:
        user = db.get_by_column(User, User.email, email, all=False)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found.",
            )
    
        user.password = get_password_hash(request.new_password)
        db.update(User, user.id, password =  user.password)
        
        return {"status": True, "message": "Password changed successfully"}
        
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not found.",
        )

# Email Verification
@router.post("/verify-email")
def verify_email(request: EmailVerifyRequest, db: PostgresQueries = Depends(get_postgres_queries)):
    """
    Verify the email.
    """
    verify_result = verify_email_otp(request.otp, request.otp_token)

    if not verify_result["status"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=verify_result["message"],
        )

    # Update the email verification status
    user = db.get_by_column(User, User.email, verify_result['email'], all=False)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )
    
    db.update(User, user.email, email_verified=True)

    return {
        "status": True,
        "message": "Email verified successfully!"
    }


