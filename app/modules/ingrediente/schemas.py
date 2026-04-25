from sqlmodel import SQLModel, Field
from typing import Optional

class IngredienteCreate(SQLModel):
    nombre: str = Field(min_length=3, max_length=100)
    descripcion: str = Field(max_length=300)
    es_alergeno: bool = False
    
class IngredienteUpdate(SQLModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    es_alergeno: Optional[bool] = None
  
class IngredientePublic(SQLModel):
    id: int
    nombre: str
    descripcion: str
    es_alergeno: bool
    
class IngredienteList(SQLModel):
    data: list[IngredientePublic]
    total: int