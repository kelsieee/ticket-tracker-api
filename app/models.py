from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users" #CREATE TABLE users

    id: Mapped[int] = mapped_column(primary_key=True) #id NUMBER PRIMARY KEY
    name: Mapped[str] = mapped_column(String(100)) #name VARCHAR(100)
    email: Mapped[str] = mapped_column(String(255), unique=True) #email VARCHAR(255) UNIQUE
    hashed_password: Mapped[str | None] = mapped_column(String(255), nullable=True) #hashed_password VARCHAR(255) NULL
    role: Mapped[str] = mapped_column(String(20), default="user", server_default="user") #role VARCHAR(20) DEFAULT 'user' (user or admin)

    tickets: Mapped[list["Ticket"]] = relationship(back_populates="assignee") #one-to-many relationship: one user can have many tickets assigned to them
    #"my partner is the attribute called assignee on the Ticket class."
    comments: Mapped[list["Comment"]] = relationship(back_populates="author")  #one-to-many relationship: one ticket can have many comments. cascade="all, delete-orphan" means that if a ticket is deleted, all its comments will also be deleted.

class Ticket(Base):
    __tablename__ = "tickets" #CREATE TABLE tickets

    id: Mapped[int] = mapped_column(primary_key=True) #id NUMBER PRIMARY KEY
    title: Mapped[str] = mapped_column(String(200)) #title VARCHAR(200)
    description: Mapped[str | None] = mapped_column(Text, nullable=True) #description TEXT NULL
    status: Mapped[str] = mapped_column(String(50), default="open") #status VARCHAR(50) DEFAULT 'open'
    priority: Mapped[str] = mapped_column(String(50), default="medium")
    client: Mapped[str | None] = mapped_column(String(100), nullable=True)
    assignee_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now()) #func.now() is a SQLAlchemy function that returns the current date and time. It is used here to set the default value of the created_at column to the current date and time when a new ticket is created.
    
    assignee: Mapped[User | None] = relationship(back_populates="tickets") # one-to-many relationship: one user can have many tickets assigned to them
    comments: Mapped[list["Comment"]] = relationship(
    back_populates="ticket", cascade="all, delete-orphan") #one-to-many relationship: one ticket can have many comments. cascade="all, delete-orphan" means that if a ticket is deleted, all its comments will also be deleted.
#SQLAlchemy also deletes the comments associated with that ticket.
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class Comment(Base):   
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    body: Mapped[str] = mapped_column(String(200))
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"))
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    ticket: Mapped[Ticket] = relationship(back_populates="comments")  #one-to-many relationship: one ticket can have many comments. cascade="all, delete-orphan" means that if a ticket is deleted, all its comments will also be deleted.
    author: Mapped[User] = relationship(back_populates="comments")  #one-to-many relationship: one ticket can have many comments. cascade="all, delete-orphan" means that if a ticket is deleted, all its comments will also be deleted.