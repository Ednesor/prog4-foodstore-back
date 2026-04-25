from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlmodel import SQLModel
from app.core.database import engine
from app.modules.categoria.router import router as categoria_router
from app.modules.producto.router import router as producto_router
from app.modules.ingrediente.router import router as ingrediente_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="FoodStore API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# app.include_router(producto_router)
app.include_router(categoria_router, prefix="/categorias", tags=["Categorías"])
app.include_router(ingrediente_router, prefix="/ingredientes", tags=["Ingredientes"])
app.include_router(producto_router, prefix="/productos", tags=["Productos"])