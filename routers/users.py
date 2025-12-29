from fastapi import APIRouter, Depends, HTTPException
from starlette import status
from typing import Annotated
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Users
from .auth import get_current_user
from passlib.context import CryptContext

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

def get_db():
    db = SessionLocal()
    try :
        yield db  # This will make keep the database connection open until
    finally:      # we sent response back to the client
        db.close()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
db_dependency = Annotated[Session,Depends(get_db)]
user_dependency = Annotated[dict,Depends(get_current_user)]

class UserVerification(BaseModel):
    password: str
    new_password: str = Field(min_length=8,max_length=64)

@router.get("/",status_code=status.HTTP_200_OK)
async def get_user(db:db_dependency,user:user_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")
    user = db.query(Users).filter(Users.username == user.get('username')).first()
    return user

@router.post("/password",status_code=status.HTTP_205_RESET_CONTENT)
async def change_password(user:user_dependency,
                          db:db_dependency,
                          user_verification:UserVerification):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")
    user_model = db.query(Users).filter(Users.username == user.get('username')).first()
    if not bcrypt_context.verify(user_verification.password,user_model.hashed_password):
        raise HTTPException(status_code=401,detail="Incorrect current Password")
    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.add(user_model)
    db.commit()
