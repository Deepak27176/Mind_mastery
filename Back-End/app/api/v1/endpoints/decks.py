from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from typing import List

from app.db.postgres_queries import PostgresQueries, get_session
from app.core.security import verify_access_token, oauth2_scheme
from app.db.models import Deck, User
from app.api.v1.request_models import DeckCreate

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

# Create a new deck
@router.post("/", tags=["Decks"])
def create_deck(
    deck_data: DeckCreate,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Create a new deck in the system.
    """
    try:
        new_deck = db.create(
            Deck,
            name=deck_data.name,
            description=deck_data.description,
            user_id=user["id"],
        )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Problem creating deck",
        )

    return Response(status_code=status.HTTP_201_CREATED, content="Deck created successfully!")

# Get list of decks
@router.get("/list", tags=["Decks"])
def get_decks(
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Retrieve a list of all decks belonging to the user.
    """
    try:
        decks = db.get_by_column(Deck, Deck.user_id, user["id"])
        print("Decks: ", decks)
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Decks not found",
        )
    
    formatted_decks = [
            {
                "id": str(deck.id),  # Convert UUID to string
                "user_id": str(deck.user_id),  # Convert UUID to string
                "name": deck.name,
                "description": "for MBBS",
                "time": "2025-01-27T18:24:14.588661",
                "owner": db.get_by_id(User, deck.user_id).to_dict(),
                "stream": deck.stream
              }
            for deck in decks
        ]
    
    return formatted_decks


# Get a specific deck by ID
@router.get("/{deck_id}", tags=["Decks"])
def get_deck(
    deck_id: str,
    user: dict = Depends(get_current_user),
    db: PostgresQueries = Depends(get_postgres_queries),
):
    """
    Retrieve a specific deck by its ID.
    """
    try:
        deck = db.get_by_id(Deck, deck_id)
        print(deck, "i got ............")
        print(type(deck.user_id), type(user["id"]))
        # deck.flashcards
        if not deck or str(deck.user_id) != user["id"]:
            raise HTTPException(    
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Deck not found or unauthorized access",
            )
    except Exception as e:
        print("DB Error: ", e)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deck not found",
        )
    return deck

