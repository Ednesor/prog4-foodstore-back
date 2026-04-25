from sqlmodel import Field, Relationship, Column
from typing import List
from app.modules.base.models import BaseModel
from sqlalchemy import JSON
from app.modules.producto.links import ProductoIngredienteLink, CategoriaProductoLink

class Producto(BaseModel, table=True):
    __tablename__ = "productos"

    nombre: str
    descripcion: str
    precio_base: str
    imagenes_url: List[str] = Field(default_factory=list, sa_column=Column(JSON))
    stock_cantidad: int = Field(default=0, ge=0)
    disponible: bool = True

    categorias: List["Categoria"] = Relationship(
        back_populates="productos",
        link_model=CategoriaProductoLink
    )
    ingredientes: List["Ingredientes"] = Relationship(
        back_populates="productos",
        link_model=ProductoIngredienteLink
    )
