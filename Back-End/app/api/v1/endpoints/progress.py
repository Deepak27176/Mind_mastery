from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme
from app.db.models import Deck, User, Progress
from app.api.v1.request_models import ProgressData, ProgressUpdateData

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

# Create Progress
@router.post("/", tags=["Progress"])
def create_progress(
    progress_data: ProgressData,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Create a new progress in the system.
    """
    try:
        # Verify if the deck belongs to the user
        user = db.get_by_id(User, user['id'])
        user_decks = user.decks
        if progress_data.deck_id not in user_decks:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Deck does not belong to user",
            )
        
        deck = db.get_by_id(Deck, progress_data.deck_id)
        total_points = get_deck_total_points(deck)

        new_progress = db.create(
            Progress,
            deck_id=progress_data.deck_id,         
            user_id=user["id"],
            total_points=total_points,
            favourable_points=0,
            unfavourable_points=0
        )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem creating progress",
        )
    
    return Response(status_code=status.HTTP_201_CREATED, content="Progress created successfully!")

# Get Progress
@router.get("/", tags=["Progress"])
def get_progress(
    progress_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Get a progress from the system.
    """
    try:
        user = db.get_by_id(User, user['id'])
        user_progresses = user.progress
        if progress_id not in user_progresses:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Progress not found or unauthorized access",
            )
        progresses = []
        if progress_id == 0 or progress_id == None:
            progress = db.get_by_id(Progress, progress_id)
            progresses.append(progress.to_dict())
        else:
            progress = db.get_by_id(Progress, progress_id)
            progresses.append(progress.to_dict())
        
        return progresses
    
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )

# Update Progress
@router.put("/", tags=["Progress"])
def update_progress(
    progress_data: ProgressUpdateData,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Update a progress in the system.
    """
    try:
        # Verify if the deck belongs to the user
        user = db.get_by_id(User, user['id'])
        user_decks = user.decks
        if progress_data.deck_id not in user_decks:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Deck does not belong to user",
            )
        
        deck = db.get_by_id(Deck, progress_data.deck_id)
        progress = db.get_by_id(Progress, progress_data.progress_id)
        questions = progress.to_dict()['answered_questions']
        now_answerd_questions = progress_data.answered_questions
        questions.add(now_answerd_questions)
        valid_points = (progress_data.favourable_points + progress_data.unfavourable_points) <= progress.total_points
        progress_data.answered_questions = str(questions)

        if not valid_points:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Invalid points",
            )
        
        progress_data.current_user_id = user["id"]
        
        updated = db.update_by_id(model=Progress, item_id=progress_data.deck_id, verify=True, **progress_data)

    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem updating progress",
        )
    
    return Response(status_code=status.HTTP_201_CREATED, content="Progress updated successfully!")

# Delete Progress
@router.delete("/", tags=["Progress"])
def delete_progress(
    progress_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Delete a progress from the system.
    """
    try:
        progress = db.get_by_id(Progress, progress_id)
        progress_user = progress.user
        authorized = str(progress_user.id) == str(user["id"])
        if authorized:
            deleted = db.delete_by_id(Progress, progress_id)
    except Exception as e:
        print("DB Error: ", e)  
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(status_code=status.HTTP_200_OK, content="Progress deleted successfully!")

# Helper Functions
# ======================================================================

def get_deck_total_points(deck):
    total_points = 0
    no_of_flashcards = len(deck.flashcards)
    no_of_mcqs = len(deck.mcqs)
    no_of_qnas = len(deck.qnas)

    flashcard_points = no_of_flashcards * 3
    mcq_points = no_of_mcqs * 1
    qna_points = no_of_qnas * 1

    total_points += flashcard_points + mcq_points + qna_points

    return total_points
