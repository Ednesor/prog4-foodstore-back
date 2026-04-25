from fastapi import APIRouter, Depends, status
from fastapi.params import Query, Path
from sqlmodel import Session
from typing import Annotated
from app.core.database import get_session
from app.modules.categoria.schemas import CategoriaCreate, CategoriaUpdate, CategoriaPublic, CategoriaList
from app.modules.categoria.service import CategoriaService

router = APIRouter()

def get_categoria_service(session: Session = Depends(get_session)) -> CategoriaService:
  return CategoriaService(session)

@router.post("/", response_model=CategoriaPublic, status_code=status.HTTP_201_CREATED, summary="Crear una nueva categoría")
def create_categoria(
    categoria: CategoriaCreate,
    service: CategoriaService = Depends(get_categoria_service)
):
    return service.create(categoria)

@router.get("/", response_model=CategoriaList, summary="Obtener todas las categorías")
def list_categorias(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    service: CategoriaService = Depends(get_categoria_service)
):
    return service.get_all(offset, limit)

@router.get("/{categoria_id}", response_model=CategoriaPublic, summary="Obtener una categoría por ID")
def get_categoria_by_id(
    categoria_id: Annotated[int, Path(gt=0)],
    service: CategoriaService = Depends(get_categoria_service)
):
    return service.get_by_id(categoria_id)

@router.patch("/{categoria_id}", response_model=CategoriaPublic, summary="Actualizar una categoría por ID")
def update_categoria(
    categoria_id: Annotated[int, Path(gt=0)],
    categoria: CategoriaUpdate,
    service: CategoriaService = Depends(get_categoria_service)
):
    return service.update(categoria_id, categoria)

@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar una categoría por ID")
def delete_categoria(
    categoria_id: Annotated[int, Path(gt=0)],
    service: CategoriaService = Depends(get_categoria_service)
):
    service.soft_delete(categoria_id)