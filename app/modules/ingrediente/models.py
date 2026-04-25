from typing import List
from app.modules.base.models import BaseModel
from app.modules.producto.links import ProductoIngredienteLink
from sqlmodel import Relationship

class Ingredientes(BaseModel, table=True):
    __tablename__ = "ingredientes"
    
    nombre: str
    descripcion: str
    es_alergeno: bool = False
    
    productos: List["Producto"] = Relationship(back_populates="ingredientes", link_model=ProductoIngredienteLink)