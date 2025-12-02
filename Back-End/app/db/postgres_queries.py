from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound
from typing import List, Optional, Type, Any
from fastapi import HTTPException, status
from sqlalchemy.future import select
from app.db.database import get_db

# Dependency to get the SQLAlchemy session
def get_session():
    return next(get_db())

class PostgresQueries:
    """
    Generic query class for interacting with PostgreSQL models.
    """
    def __init__(self, db_session: Session):
        """
        Initialize with a SQLAlchemy session.
        :param db_session: SQLAlchemy session object.
        """
        self.db = db_session

    def get_by_id(self, model: Type[Any], item_id: Any) -> Any:
        """
        Fetch a record by its primary key.
        :param model: The SQLAlchemy model class to query.
        :param item_id: The primary key value.
        :return: The model instance.
        """
        try:
            return self.db.query(model).filter(model.id == item_id).one()
        except NoResultFound:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{model.__name__} with ID {item_id} not found."
            )
    
    def delete_by_id(self, model: Type[Any], item_id: Any) -> None:
        """
        Delete a record by its primary key.
        :param model: The SQLAlchemy model class to query.
        :param item_id: The primary key value.
        """
        try:
            self.db.query(model).filter(model.id == item_id).delete()
            self.db.commit()
        except NoResultFound:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{model.__name__} with ID {item_id} not found."
            )

    def update_by_id(self, model: Type[Any], item_id: Any, verify: bool = True, **kwargs) -> None:
        """
        Update a record by its primary key.
        :param model: The SQLAlchemy model class to query.
        :param item_id: The primary key value.
        :param kwargs: Updated field values.
        """
        try:
            query = self.db.query(model).filter(model.id == item_id)
            if verify:
                if 'current_user_id' in kwargs:
                    if query.user_id != kwargs["current_user_id"]:
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail="You are not authorized to update this record."
                        )
                elif 'current_deck_id' in kwargs:
                    if query.deck_id != kwargs["current_deck_id"]:
                        raise HTTPException(
                            status_code=status.HTTP_403_FORBIDDEN,
                            detail="You are not authorized to update this record."
                        )

            query.update(kwargs)
            self.db.commit()
        except NoResultFound:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"{model.__name__} with ID {item_id} not found."
            )

    def get_by_username(self, model: Type[Any], username: str) -> Any:
        """
        Fetch a user by their username.
        :param model: The SQLAlchemy model class to query.
        :param username: The username to search for.
        :return: The model instance.
        """
        try:
            
            return self.db.query(model).filter(model.username == username).one()
        except NoResultFound:
            return None
        
    def get_by_column(self, model: Type[Any], column: str, value: Any, all=True) -> Any:
        """
        Fetch a record by a specific column value.
        :param model: The SQLAlchemy model class to query.
        :param column: The column name to filter by.
        :param value: The value to filter by.
        :return: The model instance.
        """
        try:
            if all:
                res = self.db.query(model).filter(column == value).all()
                return res
            res = self.db.query(model).filter(column == value).one()
            return res
        except NoResultFound:
            return None

    def create(self, model: Type[Any], **kwargs) -> Any:
        """
        Create a new record in the database.
        :param model: The SQLAlchemy model class to insert.
        :param kwargs: Field values for the new record.
        :return: The created model instance.
        """
        instance = model(**kwargs)
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def update(self, model: Type[Any], item_id: Any, **kwargs) -> Any:
        """
        Update an existing record.
        :param model: The SQLAlchemy model class to update.
        :param item_id: The primary key value.
        :param kwargs: Updated field values.
        :return: The updated model instance.
        """
        instance = self.get_by_id(model, item_id)
        for key, value in kwargs.items():
            setattr(instance, key, value)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def delete(self, model: Type[Any], item_id: Any) -> None:
        """
        Delete a record by its primary key.
        :param model: The SQLAlchemy model class to delete.
        :param item_id: The primary key value.
        """
        instance = self.get_by_id(model, item_id)
        self.db.delete(instance)
        self.db.commit()

    def list_all(self, model: Type[Any], limit: Optional[int] = 100) -> List[Any]:
        """
        List all records of a model.
        :param model: The SQLAlchemy model class to query.
        :param limit: Max number of records to return.
        :return: A list of model instances.
        """
        return self.db.query(model).limit(limit).all()

    def list_by_user(self, model: Type[Any], user_id: str) -> List[Any]:
        """
        List all records of a model by user_id.
        :param model: The SQLAlchemy model class to query.
        :param user_id: User ID to filter by.
        :return: A list of model instances.
        """
        return self.db.query(model).filter(model.user_id == user_id).all()

    def execute_query(self, query: str, params: Optional[dict] = None) -> List[dict]:
        """
        Execute a raw SQL query.
        :param query: The raw SQL query string.
        :param params: Parameters to bind to the query.
        :return: A list of dictionaries representing the rows.
        """
        result = self.db.execute(query, params or {}).fetchall()
        return [dict(row) for row in result]

    def list_by_foreign_key(self, model: Type[Any], foreign_key: str, value: Any) -> List[Any]:
        """
        List records filtered by a foreign key.
        :param model: The SQLAlchemy model class to query.
        :param foreign_key: The foreign key column name.
        :param value: The value to filter by.
        :return: A list of model instances.
        """
        return self.db.query(model).filter(getattr(model, foreign_key) == value).all()

# Usage example:
# db_session = get_session()
# postgres_queries = PostgresQueries(db_session)
# user = postgres_queries.get_by_id(User, user_id)
