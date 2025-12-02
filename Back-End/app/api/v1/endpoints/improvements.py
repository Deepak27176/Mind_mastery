from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme
from app.db.models import Deck, User, Improvement
from app.api.v1.request_models import ImprovementRequest

router = APIRouter()

# Dependency to provide the PostgresQueries instance
def get_postgres_queries(session: Session = Depends(get_session)):
    res = PostgresQueries(session)
    return res

# Dependency to get the current user from the token after verification
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = verify_access_token(token)
        return payload
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

# API Endpoints
# ======================================================================

# Create Improvement
@router.post("/", tags=["Improvements"])
def create_improvement(
    improvement_data: List[ImprovementRequest],
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Create a new improvement in the system.
    """
    try:
        # Verify if the deck belongs to the user
        user = db.get_by_id(User, user['id'])
        user_decks = user.decks

        for improve in improvement_data:
            if improve.deck_id not in user_decks:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="One or more decks does not belong to the user",
                )
            improve.user_id = user["id"]
            new_improvement = db.create(Improvement, **improve)

        return new_improvement
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )

# Get Improvements
@router.get("/", tags=["Improvements"])
def get_improvements(
    improvement_id: str = None,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Get all improvements from the system.
    """
    try:
        user = db.get_by_id(User, user['id'])
        user_improvements = user.improvements

        all_improvements = []

        if improvement_id is not None:
            # Get a specific improvement
            imp = db.get_by_id(Improvement, improvement_id).to_dict()
            all_improvements.append(imp)
        
        else:
            # Get all improvements
            for i in user_improvements:
                imp = db.get_by_id(Improvement, str(i.id))
                all_improvements.append(imp.to_dict())

        return all_improvements
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )

# Update Improvement
@router.put("/", tags=["Improvements"])
def update_improvement(
    improvement_id: str,
    improvement_data: ImprovementRequest,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Update an improvement in the system.
    """
    try:
        updated = db.update_by_id(model=Improvement, item_id=improvement_id, verify=True, **improvement_data)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(
        status_code=status.HTTP_200_OK,
        content="Improvement updated successfully!",
    )

# Delete Improvement
@router.delete("/", tags=["Improvements"])
def delete_improvement(
    improvement_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Delete an improvement from the system.
    """
    try:
        user = db.get_by_id(User, user["id"])
        improves = user.improvements
        authorized = improvement_id in improves
        if authorized:
            deleted = db.delete_by_id(Improvement, improvement_id)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(status_code=status.HTTP_200_OK, content="Improvement deleted successfully!")

# Helper Functions
# ======================================================================


