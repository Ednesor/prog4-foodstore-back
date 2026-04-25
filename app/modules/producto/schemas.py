# from __future__ import annotations
from sqlmodel import SQLModel, Field
from typing import Optional

class ProductoCreate(SQLModel):
    nombre: str = Field(min_length=3, max_length=100)
    descripcion: str = Field(max_length=500)
    precio_base: str
    imagenes_url: list[str] = Field(default_factory=list)
    stock_cantidad: int = Field(ge=0, default=0)
    disponible: bool = True
    categorias_ids: Optional[list[int]] = None
    ingredientes_ids: Optional[list[int]] = None

class ProductoUpdate(SQLModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio_base: Optional[str] = None
    imagenes_url: Optional[list[str]] = None
    stock_cantidad: Optional[int] = None
    disponible: Optional[bool] = None
    categorias_ids: Optional[list[int]] = None
    ingredientes_ids: Optional[list[int]] = None

class ProductoPublic(SQLModel):
    id: int
    nombre: str
    descripcion: str
    precio_base: float
    imagenes_url: list[str]
    stock_cantidad: int
    disponible: bool
    
class ProductoList(SQLModel):
    data: list[ProductoPublic]
    total: int
    
