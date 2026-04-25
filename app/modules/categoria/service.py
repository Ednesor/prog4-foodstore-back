from fastapi import HTTPException, status

from sqlmodel import Session, select
from sqlalchemy.orm import selectinload
from app.modules.categoria.models import Categoria
from app.modules.categoria.schemas import CategoriaCreate, CategoriaUpdate, CategoriaPublic, CategoriaList
from app.modules.categoria.unit_of_work import CategoriaUnitOfWork

class CategoriaService:
  def __init__(self, session: Session) -> None:
    self._session = session
    
  def _get_or_404(self, uow: CategoriaUnitOfWork, categoria_id: int) -> Categoria:
    categoria = uow.categorias.get_by_id(categoria_id)
    if not categoria:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada")
    return categoria
  
  def _assert_nombre_unique(self, uow: CategoriaUnitOfWork, nombre: str) -> None:
    if uow.categorias.get_by_nombre(nombre):
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Ya existe una categoría con ese nombre")
      
  def create(self, data: CategoriaCreate) -> Categoria:
    with CategoriaUnitOfWork(self._session) as uow:
      self._assert_nombre_unique(uow, data.nombre)
      categoria = Categoria.model_validate(data)
      uow.categorias.add(categoria)
      
      result = CategoriaPublic.model_validate(categoria)
      return result

  def get_all(self, offset: int = 0, limit: int = 100) -> CategoriaList:
    with CategoriaUnitOfWork(self._session) as uow:
      categorias = uow.categorias.get_active(offset, limit)
      total = uow.categorias.count()
      
      result = CategoriaList(
        total=total,
        data=[CategoriaPublic.model_validate(c) for c in categorias]
      )
      return result
    
  def get_by_id(self, categoria_id: int) -> CategoriaPublic:
    with CategoriaUnitOfWork(self._session) as uow:
      categoria = self._get_or_404(uow, categoria_id)
      result = CategoriaPublic.model_validate(categoria)
    return result
  
  def update(self, categoria_id: int, data: CategoriaUpdate) -> CategoriaPublic:
    with CategoriaUnitOfWork(self._session) as uow:
      categoria = self._get_or_404(uow, categoria_id)
      
      if data.nombre and data.nombre != categoria.nombre:
        self._assert_nombre_unique(uow, data.nombre)
      
      categoria_data = data.model_dump(exclude_unset=True)
      for key, value in categoria_data.items():
        setattr(categoria, key, value)
      
      uow.categorias.update(categoria)
      
      result = CategoriaPublic.model_validate(categoria)
      return result
    
  def soft_delete(self, categoria_id: int) -> None:
    with CategoriaUnitOfWork(self._session) as uow:
      if not uow.categorias.soft_delete(categoria_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada")