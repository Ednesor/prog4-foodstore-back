from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.params import Query, Path
from sqlmodel import Session
from typing import Annotated
from app.core.database import get_session
from app.modules.producto.schemas import ProductoCreate, ProductoUpdate, ProductoPublic, ProductoList
from app.modules.producto.service import ProductoService

router = APIRouter()

def get_producto_service(session: Session = Depends(get_session)) -> ProductoService:
    return ProductoService(session)

@router.post("/", response_model=ProductoPublic, status_code=status.HTTP_201_CREATED, summary="Crear un nuevo producto")
def create_producto(
    producto: ProductoCreate,
    service: ProductoService = Depends(get_producto_service)
):
    return service.create(producto)

@router.get("/", response_model=ProductoList, summary="Obtener todos los productos")
def list_productos(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    service: ProductoService = Depends(get_producto_service)
):
    return service.get_all(offset, limit)

@router.get("/{producto_id}", response_model=ProductoPublic, summary="Obtener un producto por ID")
def read_producto(
    producto_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    return service.get_by_id(producto_id)

@router.patch("/{producto_id}", response_model=ProductoPublic, summary="Actualizar un producto")
def update_producto(
    producto_id: Annotated[int, Path(gt=0)],
    producto: ProductoUpdate,
    service: ProductoService = Depends(get_producto_service)
):
    return service.update(producto_id, producto)

@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar un producto")
def delete_producto(
    producto_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    service.soft_delete(producto_id)

@router.post("/{producto_id}/categorias/{categoria_id}", status_code=status.HTTP_201_CREATED, summary="Asignar categoría a producto")
def add_categoria_to_producto(
    producto_id: Annotated[int, Path(gt=0)],
    categoria_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    success = service.add_categoria(producto_id, categoria_id)
    if not success:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Producto o categoría no encontrada")
    return {"message": "Categoría asignada"}

@router.post("/{producto_id}/ingredientes/{ingrediente_id}", status_code=status.HTTP_201_CREATED, summary="Asignar ingrediente a producto")
def add_ingrediente_to_producto(
    producto_id: Annotated[int, Path(gt=0)],
    ingrediente_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    success = service.add_ingrediente(producto_id, ingrediente_id)
    if not success:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Producto o ingrediente no encontrado")
    return {"message": "Ingrediente asignado"}

@router.get("/categoria/{categoria_id}", response_model=list[ProductoPublic], summary="Obtener productos por categoría")
def list_productos_por_categoria(
    categoria_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    return service.get_by_categoria(categoria_id)

@router.get("/ingrediente/{ingrediente_id}", response_model=list[ProductoPublic], summary="Obtener productos por ingrediente")
def list_productos_por_ingrediente(
    ingrediente_id: Annotated[int, Path(gt=0)],
    service: ProductoService = Depends(get_producto_service)
):
    return service.get_by_ingrediente(ingrediente_id)