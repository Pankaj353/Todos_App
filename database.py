from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base


#Location of the data base
SQL_ALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db'

#An engine to make the connection for each session
engine = create_engine(SQL_ALCHEMY_DATABASE_URL,connect_args={"check_same_thread":False})

#A local session for the each database call
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# A Base class to be used to define the model of the table to be used in the database
Base = declarative_base()