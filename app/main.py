from app.database import engine, Base, SessionLocal
from app.models import User

Base.metadata.create_all(bind=engine) #"Look at all the models registered with Base and create their database tables if they don't already exist."


with SessionLocal() as session:
    exists = session.scalars(
        select(User).where(User.email == "john@example.com")
    ).first()

    if exists is None:
        session.add(User(name="John", email="john@example.com"))
        session.commit()