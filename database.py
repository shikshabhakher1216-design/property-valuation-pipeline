# import
from sqlalchemy import create_engine

from sqlalchemy.ext.declarative import declarative_base

from sqlalchemy.orm import sessionmaker

# create connection
DATABASE_URL = "postgresql://postgre:<Your_Password>@localhost/Property_Valuation"

# create engine
engine = create_engine(DATABASE_URL)

#create session
SessionLocal = sessionmaker(bind = engine)

# create base
Base = declarative_base()

# create dependency function
def get_db():

    db = SessionLocal()

    try:

        yield db

    finally:

        db.close()

    # phase 1 completed
