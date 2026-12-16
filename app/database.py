from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


# 1. Database connection
# DATABASE_URL = "postgresql+psycopg://tickets:tickets@localhost:5440/tickets"
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://tickets:tickets@localhost:5440/tickets",
)
engine = create_engine(DATABASE_URL)


# 2. Session factory
SessionLocal = sessionmaker(bind=engine)  
#sessionlocal is a session factory that is bound to the engine. It will create new Session objects that are connected to the database specified by the engine.

# 3. Base class for all database models
class Base(DeclarativeBase):
    pass

def get_session() -> Iterator[Session]:
    """type hint: Yield a new Session object, and close it when done. The Session object is used to interact with the database, such as querying, inserting, updating, and deleting records."""
    session = SessionLocal() #creates a new Session object that is connected to the database specified by the engine. It is used to interact with the database, such as querying, inserting, updating, and deleting records.
    try:
        yield session #yield gives a value to the caller and pauses the function. The next time the caller calls next() on the iterator, the function resumes where it left off, after the yield statement.
    finally:
        session.close()  # cleanup: ALWAYS runs whether or not an exception is raised.   
 

"""gen = get_session()  #creates a generator object that can be used to get a new Session object.
It is used to interact with the database, such as querying, inserting, updating, and deleting records.
caller example - 
def list_tickets(session: Session = Depends(get_session)):
    return session.scalars(select(Ticket)).all()

session = next(gen)  #gets a new Session object from the generator 
gen.close()  #closes the generator and cleans up the Session object.  ."""

