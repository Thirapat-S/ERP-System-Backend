from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import Base, engine
from app.models import *
from app.routes import register_routes

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("Create table successfully")
    yield

app = FastAPI(lifespan=lifespan)
# app = FastAPI()
register_routes(app)

@app.get('/')
def read_root():
    return {"Hello": "World"}