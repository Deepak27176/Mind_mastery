from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme, get_password_hash
from app.db.models import User
from app.api.v1.response_models import UserResponse
from app.api.v1.request_models import RegisterRequest
from app.api.notify import send_email_otp

router = APIRouter()

# Dependency to provide the PostgresQueries instance
def get_postgres_queries(session: Session = Depends(get_session)):
    return PostgresQueries(session)

# Dependency to retrieve the current user from the token
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_access_token(token)
        return payload
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

@router.post("/")
def register(
    request: RegisterRequest,
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Register a new user in the system.
    """
    # Check if the username already exists
    user = db.get_by_column(User, User.username, request.username)
    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User with username {request.username} already exists.",
        )

    # Create a new user
    new_user = db.create(
        User,
        first_name=request.first_name,
        last_name=request.last_name,
        username=request.username,
        email=request.email,
        password=get_password_hash(request.password),
        institute=request.institute,
    )

    response = send_email_otp(request.email)

    return {"id": new_user.id, "username": new_user.username, "otp_token": response["otp_token"]}

@router.get("/{username}", tags=["Users"])
def get_user(
    username: str,
    user=Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Retrieve details of a specific user by username.
    """
    user = db.get_by_column(User, User.username, username, all=False)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with username {username} not found.",
        )

    # Convert UUID to string for serialization
    return user.to_dict()
