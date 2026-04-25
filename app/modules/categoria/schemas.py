from typing import Optional, List
from sqlmodel import SQLModel, Field

class CategoriaCreate(SQLModel):
    """Schema para crear una categoría"""
    nombre: str = Field(min_length=2, max_length=100, description="Nombre de la categoría")
    descripcion: str = Field(max_length=200, description="Descripción de la categoría")
    imagen_url: str = Field(max_length=200, description="URL de la imagen de la categoría")
    parent_id: Optional[int] = Field(default=None)

class CategoriaUpdate(SQLModel):
    """Schema para actualizar una categoría"""
    nombre: Optional[str] = Field(default=None, min_length=2, max_length=100, description="Nombre de la categoría")
    descripcion: Optional[str] = Field(default=None, max_length=200, description="Descripción de la categoría")
    imagen_url: Optional[str] = Field(default=None, max_length=200, description="URL de la imagen de la categoría")
    parent_id: Optional[int] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)

class CategoriaPublic(SQLModel):
    """Schema de respuesta para categoría"""
    id: int
    nombre: str
    descripcion: str
    imagen_url: str
    parent_id: Optional[int] = Field(default=None)

class CategoriaList(SQLModel):
    """Schema de respuesta para lista de categorías"""
    data: List[CategoriaPublic]
    total: int