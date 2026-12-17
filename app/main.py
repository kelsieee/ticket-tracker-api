
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_session
from app.models import Comment, Ticket, User
from app.schemas import (
    CommentCreate,
    CommentRead,
    TicketCreate,
    TicketRead,
    TicketUpdate,
    Token,
    UserRead,
    UserRegister,
)
from app.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_admin,
    verify_password,
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # startup: runs once when the server starts
    with SessionLocal() as session:
        exists = session.scalars(
            select(User).where(User.email == "john@example.com")
        ).first()
        if exists is None:
            session.add(User(name="John", email="john@example.com"))
            session.commit()
    yield #server is running


app = FastAPI(lifespan=lifespan) #tells FastAPI to use the lifespan context manager to run startup code when the server starts. The startup code creates a user if it doesn't already exist.
"""
app = FastAPI()

#Base.metadata.create_all(bind=engine) #"Look at all the models registered with Base and create their database tables if they don't already exist."

#seed script to create a user if it doesn't already exist
with SessionLocal() as session:
    exists = session.scalars(
        select(User).where(User.email == "john@example.com")
    ).first()

    if exists is None:
        session.add(User(name="John", email="john@example.com"))
        session.commit()
#Ticket object  →  TicketRead (picks the fields)  →  JSON
"""

@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hello World"}

@app.get("/users", response_model=list[UserRead]) 
def list_users(session: Session = Depends(get_session)) -> list[User]:
    return session.scalars(select(User)).all()   #returns a list of User objects from the database. The response_model=list[UserRead] tells FastAPI to convert each User object into a UserRead object, which is then converted to JSON for the response.

@app.get("/users/{user_id}", response_model=UserRead)
def get_user(user_id: int, session: Session = Depends(get_session)) -> User:    
    user = session.get(User, user_id) #shortcut for fetching one row by primary key. 
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user 

@app.get("/tickets", response_model=list[TicketRead])
def list_tickets(
    status: str | None = None,                    # filter inputs
    priority: str | None = None,
    client: str | None = None,
    limit: int = Query(10, ge=1, le=100),         # pagination inputs
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_session),
) -> list[Ticket]:
    query = select(Ticket)                        # same starting query as before

    if status is not None:                        # add a condition only if sent
        query = query.where(Ticket.status == status)
    if priority is not None:
        query = query.where(Ticket.priority == priority)
    if client is not None:
        query = query.where(Ticket.client == client)

    query = query.order_by(Ticket.id).limit(limit).offset(offset)
    return session.scalars(query).all()           # same last line as before


@app.get("/tickets/{ticket_id}", response_model=TicketRead)
def get_ticket(ticket_id: int, session: Session = Depends(get_session)) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@app.get("/comments", response_model=list[CommentRead])
def list_comments(session: Session = Depends(get_session)) -> list[Comment]:
    return session.scalars(select(Comment)).all()

@app.get("/comments/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, session: Session = Depends(get_session)) -> Comment:
    comment = session.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@app.get("/tickets/{ticket_id}/comments", response_model=list[CommentRead])
def list_ticket_comments(ticket_id: int, session: Session = Depends(get_session)) -> list[Comment]:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket.comments

@app.post("/tickets", response_model=TicketRead, status_code=201)
def create_ticket(data: TicketCreate, session: Session = Depends(get_session)) -> Ticket:
    ticket_obj = Ticket(**data.model_dump(mode="json")) 
    """
    JSON text  →  TicketCreate object  →  dict  →  keyword arguments  →  Ticket object
(client)      (FastAPI parses it)    (model_dump)   (** unpacks)       (the constructor)
    """
    session.add(ticket_obj)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Ticket already exists")
    session.refresh(ticket_obj)
    return ticket_obj

@app.post("/tickets/{ticket_id}/comments", response_model=CommentRead, status_code=201)
def create_comment(
    ticket_id: int,
    data: CommentCreate,
    session: Session = Depends(get_session),
) -> Comment:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    """
    JSON text  →  CommentCreate object  →  dict  →  keyword arguments  →  Comment object
(client)      (FastAPI parses it)    (model_dump)   (** unpacks)       (the constructor)

    """
    comment = Comment(**data.model_dump(mode="json"), ticket_id=ticket_id)
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment

"""
@app.post("/users", response_model=UserRead, status_code=201)
def create_user(data: UserCreate, session: Session = Depends(get_session)) -> User:
    
    (comment): JSON text  →  UserCreate object  →  dict  →  keyword arguments  →  User object
(client)      (FastAPI parses it)    (model_dump)   (** unpacks)       (the constructor)
    
    user = User(**data.model_dump(mode="json"))
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")
    session.refresh(user)
    return user
"""
@app.delete("/tickets/{ticket_id}", status_code=204)
def delete_ticket(
    ticket_id: int,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin),
) -> None:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    session.delete(ticket)
    session.commit()
"""
changes is a dict of only the fields the client included. For our request it's {"status": "closed"}. If you hadn't used exclude_unset=True,
you'd get every field, and the ones the client never mentioned would come back as None and wipe out the real values.
"""
@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    session: Session = Depends(get_session),
) -> Ticket:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")

    changes = data.model_dump(mode="json", exclude_unset=True)
    for field, value in changes.items():
        setattr(ticket, field, value)

    if "status" in changes:
        if changes["status"] == "closed":
            if ticket.resolved_at is None:
                ticket.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None)
        else:
            ticket.resolved_at = None

    session.commit()
    session.refresh(ticket)
    return ticket

@app.post("/auth/register", response_model=UserRead, status_code=201)
def register(data: UserRegister, session: Session = Depends(get_session)) -> User:
    user = User(
        name=data.name,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")
    session.refresh(user)
    return user

@app.post("/auth/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session),
) -> dict:
    user = session.scalars(select(User).where(User.email == form.username)).first()
    if (
        user is None
        or user.hashed_password is None
        or not verify_password(form.password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


@app.get("/auth/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user

@app.get("/stats")
def get_stats(session: Session = Depends(get_session)) -> dict[str, Any]:
    by_status = session.execute(
        text("SELECT status, COUNT(*) AS total FROM tickets GROUP BY status")
    ).all()

    avg_hours = session.execute(
        text("""
            SELECT ROUND(EXTRACT(EPOCH FROM AVG(resolved_at - created_at)) / 3600, 2)
            FROM tickets
            WHERE resolved_at IS NOT NULL
        """)
    ).scalar()

    return {
        "tickets_by_status": {row.status: row.total for row in by_status},
        "avg_resolution_hours": float(avg_hours) if avg_hours is not None else None,
    }