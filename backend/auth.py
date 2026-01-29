from database import get_db
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    password_hash = Column(String)

def create_user(db, email, password):
    from sqlalchemy.exc import IntegrityError
    user = User(email=email, password_hash=generate_password_hash(password))
    db.add(user)
    try:
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False

def verify_user(db, email, password):
    user = db.query(User).filter(User.email==email).first()
    if user and check_password_hash(user.password_hash, password):
        return True
    return False
