from typing import Annotated
from fastapi import APIRouter,Depends,HTTPException,Path
from pydantic import BaseModel, Field
from starlette import status
from models import Todos
from database import SessionLocal
from .auth import get_current_user


router = APIRouter()

def get_db():
    db = SessionLocal()
    try :
        yield db  # This will make keep the database connection open until
    finally:      # we sent response back to the client
        db.close()

db_dependency = Annotated[SessionLocal,Depends(get_db)]
user_dependency = Annotated[dict,Depends(get_current_user)]

class TodoRequest(BaseModel):
    title:str = Field(min_length=3)
    description:str = Field(min_length=3,max_length=100)
    priority:int = Field(gt=0,lt=6)
    complete:bool

@router.get("/",status_code=status.HTTP_200_OK)
async def read_all(db:db_dependency,user:user_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")
    return db.query(Todos).filter(Todos.owner_id==user.get("user_id")).all()

@router.get("/todos/{todo_id}",status_code=status.HTTP_200_OK)
async def get_todo(user:user_dependency,db:db_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")

    todo_model =db.query(Todos).filter(Todos.id == todo_id)\
                 .filter(Todos.owner_id==user.get("user_id")).first()
    if todo_model is not None:
        return todo_model
    return HTTPException(status_code = 404,detail="Not found")


@router.post("/todos",status_code=status.HTTP_201_CREATED)
async def create_todo(todo_req:TodoRequest,db:db_dependency,
                      user:user_dependency):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")
    todo_model =Todos(**todo_req.model_dump(),owner_id=user.get('user_id'))
    db.add(todo_model)
    db.commit()


@router.put("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(user:user_dependency,
                      db:db_dependency,
                      todo_req:TodoRequest,
                      todo_id:int =Path(gt=0)
                      ):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")

    todo_model = db.query(Todos).filter(Todos.id == todo_id)\
                .filter(Todos.owner_id == user.get('user_id')).first()
    if todo_model is not None:
        todo_model.title = todo_req.title
        todo_model.description = todo_req.description
        todo_model.priority = todo_req.priority
        todo_model.complete = todo_req.complete
        db.add(todo_model)  # use the same todo_model so sqlalchemy will know we are updating
        db.commit()         # otherwise it will create a new one
    else:
        raise HTTPException(status_code=404,detail="Notfound")

@router.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo( user:user_dependency,
                       db:db_dependency,todo_id:int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=401,detail="Authentication Failed")
    todo_model = (db.query(Todos).filter(Todos.id == todo_id)
                  .filter(Todos.owner_id == user.get('user_id')).first())
    if todo_model is None:
        raise HTTPException(status_code=404,detail="Todo id not found")
    #db.query(Todos).filter(Todos.id == todo_id).delete()
    db.delete(todo_model)
    db.commit()


