from datetime import datetime

from sqlmodel import Field, Column, Integer, ForeignKey, Relationship
from typing import List, Optional
from app.modules.producto.links import CategoriaProductoLink
from app.modules.base.models import BaseModel

class Categoria(BaseModel, table=True):
    __tablename__ = "categorias"

    parent_id: Optional[int] = Field(default=None, foreign_key="categorias.id")
    nombre: str
    descripcion: str
    imagen_url: str

    parent: Optional["Categoria"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Categoria.id"}
    )
    children: List["Categoria"] = Relationship(
        back_populates="parent"
    )
    productos: List["Producto"] = Relationship(
        back_populates="categorias",
        link_model=CategoriaProductoLink
    )