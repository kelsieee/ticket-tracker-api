from sqlalchemy import select
from sqlalchemy.orm import Session
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.exc import IntegrityError

from app.database import engine, Base, SessionLocal, get_session
from app.models import Ticket, User, Comment
from app.schemas import TicketCreate, UserCreate, CommentCreate, UserRead, CommentRead, TicketRead

app = FastAPI()

Base.metadata.create_all(bind=engine) #"Look at all the models registered with Base and create their database tables if they don't already exist."

#seed script to create a user if it doesn't already exist
with SessionLocal() as session:
    exists = session.scalars(
        select(User).where(User.email == "john@example.com")
    ).first()

    if exists is None:
        session.add(User(name="John", email="john@example.com"))
        session.commit()
#Ticket object  →  TicketRead (picks the fields)  →  JSON

@app.get("/")
def root():
    return {"message": "Hello World"}

@app.get("/users", response_model=list[UserRead]) 
def list_users(session: Session = Depends(get_session)) -> list[User]:
    return session.scalars(select(User)).all()   

@app.get("/users/{user_id}", response_model=UserRead)
def get_user(user_id: int, session: Session = Depends(get_session)) -> User:    
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user 

@app.get("/tickets", response_model=list[TicketRead])
def list_tickets(session: Session = Depends(get_session)) -> list[Ticket]:
    return session.scalars(select(Ticket)).all()    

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
def create_ticket(ticket: TicketCreate, session: Session = Depends(get_session)) -> Ticket:
    ticket_obj = Ticket(**ticket.model_dump(mode="json"))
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

    comment = Comment(**data.model_dump(mode="json"), ticket_id=ticket_id)
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment
    
@app.post("/users", response_model=UserRead, status_code=201)
def create_user(data: UserCreate, session: Session = Depends(get_session)) -> User:
    user = User(**data.model_dump(mode="json"))
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")
    session.refresh(user)
    return user

@app.delete("/tickets/{ticket_id}", status_code=204)
def delete_ticket(ticket_id: int, session: Session = Depends(get_session)) -> None:
    ticket = session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    session.delete(ticket)
    session.commit()