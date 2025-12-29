from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,Path
from pydantic import BaseModel, Field
from starlette import status
from models import Todos
from database import SessionLocal
from .auth import get_current_user


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

def get_db():
    db = SessionLocal()
    try :
        yield db  # This will make keep the database connection open until
    finally:      # we sent response back to the client
        db.close()

db_dependency = Annotated[SessionLocal,Depends(get_db)]
user_dependency = Annotated[dict,Depends(get_current_user)]

@router.get("/todos",status_code=status.HTTP_200_OK)
async def get_todos(user:user_dependency,
                    db:db_dependency):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Authentication Failed")
    return db.query(Todos).all()

@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependency,
                    db:db_dependency,
                    todo_id:int=Path(gt=0)):
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication Failed")
    todo_model =db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    db.delete(todo_model)
    db.commit()
