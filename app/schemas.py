from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field
#BaseModel : the parent class that gives a class validation powers
#Enum: An Enum is for a fixed, small list of allowed values. An email has infinitely many valid values, so you can't list them. You describe its format instead.
class Status(str, Enum):
    open = "open"
    in_progress = "in_progress"
    closed = "closed"

class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    #shape of the input here is json (from api)

class UserRead(UserCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    #It inherits name and email from UserCreate, so you don't repeat them, and adds id. So UserRead has three fields: name, email, id.
    #shape of the input here is a database object (from db) - it can read from an object's attributes, not just from a dictionary. 
    #That's what allows you to turn a SQLAlchemy database object into a schema.

class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = ""
    status: Status = Status.open
    priority: Priority = Priority.medium
    assignee_id: int | None = None


class TicketRead(TicketCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class CommentCreate(BaseModel):
    body: str = Field(min_length=1)
    ticket_id: int
    author_id: int


class CommentRead(CommentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

#It lets a Pydantic schema read data from an object's attributes, not only from a dictionary. 
#That's what allows you to turn a SQLAlchemy database object into a schema
