from app.database import engine, Base, SessionLocal
from app.models import User
from app.schemas import UserCreate, UserRead

Base.metadata.create_all(bind=engine) #"Look at all the models registered with Base and create their database tables if they don't already exist."

#seed script to create a user if it doesn't already exist
#replace eventually with app=FastAPI() startup event that checks for a user and creates one if it doesn't exist
with SessionLocal() as session:
    exists = session.scalars(
        select(User).where(User.email == "john@example.com")
    ).first()

    if exists is None:
        session.add(User(name="John", email="john@example.com"))
        session.commit()

"""
ask for data: session.scalars(select(Ticket))
stage changes: session.add(ticket)
save them: session.commit()

"""

"""


@app.post("/users", response_model=UserRead, status_code=201)
def create_user(data: UserCreate, session: Session = Depends(get_session)) -> User:
    user = User(name=data.name, email=data.email)
    session.add(user)
    session.commit()
    session.refresh(user)  # refresh the user object with the data from the database
    return user
"""