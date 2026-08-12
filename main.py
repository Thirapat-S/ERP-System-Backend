from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import Base, engine
from app.models import *
from app.routes import userRoute, roleRoute, customerRoute, provinceRoute, districtRoute, supplierRoute, authRoute

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("Create table successfully")
    yield

app = FastAPI(lifespan=lifespan)
# app = FastAPI()

app.include_router(userRoute.router)
app.include_router(roleRoute.router)
app.include_router(customerRoute.router)
app.include_router(provinceRoute.router)
app.include_router(districtRoute.router)
app.include_router(supplierRoute.router)
app.include_router(authRoute.router)

@app.get('/')
def read_root():
    return {"Hello": "World"}