from fastapi import APIRouter, Depends, status
from fastapi.params import Query, Path
from sqlmodel import Session
from typing import Annotated
from app.core.database import get_session
from app.modules.ingrediente.schemas import IngredienteCreate, IngredienteUpdate, IngredientePublic, IngredienteList
from app.modules.ingrediente.service import IngredienteService

router = APIRouter()

def get_ingrediente_service(session: Session = Depends(get_session)) -> IngredienteService:
    return IngredienteService(session)

@router.post("/", response_model=IngredientePublic, status_code=status.HTTP_201_CREATED, summary="Crear un nuevo ingrediente")
def create_ingrediente(
    ingrediente: IngredienteCreate,
    service: IngredienteService = Depends(get_ingrediente_service)
):
    return service.create(ingrediente)

@router.get("/", response_model=IngredienteList, summary="Obtener todos los ingredientes")
def list_ingredientes(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    service: IngredienteService = Depends(get_ingrediente_service)
):
    return service.get_all(offset, limit)

@router.get("/{ingrediente_id}", response_model=IngredientePublic, summary="Obtener un ingrediente por ID")
def read_ingrediente(
    ingrediente_id: Annotated[int, Path(gt=0)],
    service: IngredienteService = Depends(get_ingrediente_service)
):
    return service.get_by_id(ingrediente_id)

@router.patch("/{ingrediente_id}", response_model=IngredientePublic, summary="Actualizar un ingrediente")
def update_ingrediente(
    ingrediente_id: Annotated[int, Path(gt=0)],
    ingrediente: IngredienteUpdate,
    service: IngredienteService = Depends(get_ingrediente_service)
):
    return service.update(ingrediente_id, ingrediente)

@router.delete("/{ingrediente_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un ingrediente")
def delete_ingrediente(
    ingrediente_id: Annotated[int, Path(gt=0)],
    service: IngredienteService = Depends(get_ingrediente_service)
):
    service.soft_delete(ingrediente_id)