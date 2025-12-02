from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme
from app.db.models import Flashcard, Deck, QnA, User, MCQ
from app.api.v1.request_models import FlashcardCreate, QnACreateData, MCQCreateData

router = APIRouter()

# Dependency to provide the PostgresQueries instance
def get_postgres_queries(session: Session = Depends(get_session)):
    return PostgresQueries(session)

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

# Create a new flashcard
@router.post("/flashcards", tags=["Flashcards"])
def create_flashcard(
    flash_card_data: FlashcardCreate,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Create a new flashcard in the system.
    """
    try:
        new_flashcard = db.create(
            Flashcard,
            front=flash_card_data.front,
            back=flash_card_data.back,
            deck_id=str(flash_card_data.deck_id),
            justification=flash_card_data.justificatoion,
        )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem creating flashcard",
        )
    
    return Response(status_code=status.HTTP_201_CREATED, content="Flashcard created successfully!")

# Get list of flashcards for a deck
@router.get("/flashcards", tags=["Flashcards"])
def get_flashcards(
    deck_id: Optional[int] = None,
    practice: Optional[bool] = False,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Retrieve a list of all decks with flashcards in the system.
    """
    try:
        if deck_id is None:
            user = db.get_by_id(User, user.id)
            decks = user.decks
        else:
            deck = db.get_by_id(Deck, item_id=deck_id)
            if not deck or str(deck.user_id) != user["id"]:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Deck not found or unauthorized access",
                )
            decks = [deck]
        
        all_flashcards = []
        for deck in decks:
            all_flashcards += deck.flashcards

    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return all_flashcards

# Delete a flashcard
@router.delete("/flashcards", tags=["Flashcards"])
def delete_flashcard(
    flashcard_id: int,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Delete a flashcard from the system.
    """
    try:
        authorized = does_it_belong_to_user(db, flashcard_id, user["id"], model=Flashcard)
        if authorized:
            deleted = db.delete_by_id(Flashcard, flashcard_id)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(status_code=status.HTTP_200_OK, content="Flashcard deleted successfully!")

# Update a flashcard
@router.put("/flashcards", tags=["Flashcards"])
def update_flashcard(
    flashcard_id: int,
    flashcard_data: FlashcardCreate,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Update a flashcard in the system.
    """
    try:
        flashcard_data['current_user_id'] = user["id"]
        updated = db.update_by_id(model=Flashcard, item_id=flashcard_id, verify=True, kwargs=flashcard_data)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(
        status_code=status.HTTP_200_OK,
        content="Flashcard updated successfully!",
)

# ===================================================
# QNAs
# ===================================================

# Create a new qna
@router.post("/qnas", tags=["Qnas"])
def create_qna(
        quiz_data: QnACreateData,
        user: dict = Depends(get_current_user),
        db: PostgresQueries = Depends(get_postgres_queries),    
):
    """
    Create a new qna in the system.
    """
    
    # Verify if the deck belongs to the user
    user = db.get_by_id(User, user.id)
    user_decks = user.decks
    if quiz_data.deck_id not in user_decks:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Deck does not belong to user",
        )
    
    try:
        new_qna = db.create(
            QnA,
            question=quiz_data.question,
            correct_answer=quiz_data.correct_answer,
            deck_id=str(quiz_data.deck_id),
            justification=quiz_data.justification,
            is_case_based=quiz_data.is_case_based
        )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem creating qna",
        )
    
    return Response(status_code=status.HTTP_201_CREATED, content=new_qna)

@router.get("/qnas", tags=["Qnas"])
def get_qnas(
    deck_id: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries)   
):
    """
    Retrieve a list of all qnas in the system.
    """
    if deck_id is None:
        user = db.get_by_id(User, user['id'])
        decks = user.decks
    else:
        decks = []
        user = db.get_by_id(User, user['id'])
        for deck in user.decks:
            if str(deck.id) == deck_id:
                decks = [deck]
                break
        
        if len(decks) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found or unauthorized access",
            )
    
    all_qnas = []
    for deck in decks:
        all_qnas += deck.qnas

    return all_qnas

# Delete a QnA
@router.delete("/qnas", tags=["Qnas"])
def delete_qna(
    qna_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries)
):
    """
    Delete a qna from the system.
    """
    try:
        authorized = does_it_belong_to_user(db, qna_id, user["id"], model=QnA)
        if authorized:
            deleted = db.delete_by_id(QnA, qna_id)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(status_code=status.HTTP_200_OK, content="QnA deleted successfully!")

# Update a QnA
@router.put("/qnas", tags=["Qnas"])
def update_qna(
    qna_id: str,
    qna_data: QnACreateData,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Update a qna in the system.
    """
    try:
        authorized = does_it_belong_to_user(db, qna_id, user["id"], model=QnA)
        if authorized:
            updated = db.update_by_id(model=QnA, item_id=qna_id, verify=False, kwargs=qna_data)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )

# ==================================================
# MCQs
# ==================================================

# Create a new mcq
@router.post("/mcqs", tags=["MCQs"])
def create_mcq(
    mcq_data: MCQCreateData,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Create a new mcq in the system.
    """
    try:
        new_mcq = db.create(
            MCQ,
            deck_id = mcq_data.deck_id,
            question = mcq_data.question,
            options = mcq_data.options,
            correct_option = mcq_data.correct_answer,
            justification = mcq_data.justification,
        )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem creating mcq",
        )
    
    return Response(status_code=status.HTTP_201_CREATED, content=new_mcq)

# Get all mcqs
@router.get("/mcqs", tags=["MCQs"])
def get_mcqs(
    deck_id: Optional[str] = None,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries)   
):
    """
    Retrieve a list of all mcqs in the system.
    """
    if deck_id is None:
        user = db.get_by_id(User, user['id'])
        decks = user.decks
    else:
        decks = []
        user = db.get_by_id(User, user['id'])
        for deck in user.decks:
            if str(deck.id) == deck_id:
                decks = [deck]
                break
        
        if len(decks) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found or unauthorized access",
            )
    
    all_mcqs = []
    for deck in decks:
        all_mcqs += deck.mcqs

    return all_mcqs

# Delete a mcq
@router.delete("/mcqs", tags=["MCQs"])
def delete_mcq(
    mcq_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries)
):
    """
    Delete a mcq from the system.
    """
    try:
        authorized = does_it_belong_to_user(db, mcq_id, user["id"], model=MCQ)
        if authorized:
            deleted = db.delete_by_id(MCQ, mcq_id)
    except Exception as e:
        print("DB Error: ", e)        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return Response(status_code=status.HTTP_200_OK, content="MCQ deleted successfully!")

# ===================================================
# Utility Functions
# ===================================================

def get_flashcards_by_deck_id(db: PostgresQueries, deck_id: int):
    """
    Retrieve all flashcards belonging to a specific deck.
    """
    try:
        flashcards = db.list_all_by_column(Flashcard, Flashcard.deck_id, deck_id)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return flashcards

def get_decks_by_user_id(db: PostgresQueries, user_id: int):
    """
    Retrieve all decks belonging to a specific user.
    """
    try:
        decks = db.get_by_column(Deck, Deck.user_id, user_id)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )
    return decks

def does_it_belong_to_user(db, item_id, user_id, model):
    try:
        user = db.get_by_id(User, user_id)
        deck_ids = [str(user.deck_id) for user in user.decks]
        item = db.get_by_id(model, item_id)
        if str(item.deck_id) not in deck_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Item not found or unauthorized access",
            )
        return True
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Error: {e}",
        )

