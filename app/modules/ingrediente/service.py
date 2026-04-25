from fastapi import HTTPException, status
from sqlmodel import Session

from app.modules.ingrediente.models import Ingredientes
from app.modules.ingrediente.unit_of_work import IngredienteUnitOfWork
from app.modules.ingrediente.schemas import IngredienteCreate, IngredienteUpdate, IngredientePublic, IngredienteList

class IngredienteService:
  def __init__(self, session: Session) -> None:
    self._session = session
    
  def _get_or_404(self, uow: IngredienteUnitOfWork, ingrediente_id: int) -> Ingredientes:
    ingrediente = uow.ingredientes.get_by_id(ingrediente_id)
    if not ingrediente:
      raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Ingrediente no encontrado")
    return ingrediente
  
  def _assert_nombre_unique(self, uow: IngredienteUnitOfWork, nombre: str) -> None:
    existing = uow.ingredientes.get_by_nombre(nombre)
    if existing:
      raise HTTPException(status.HTTP_409_CONFLICT, detail="Ya existe un ingrediente con ese nombre")
    
  def create(self, data: IngredienteCreate) -> IngredientePublic:
    with IngredienteUnitOfWork(self._session) as uow:
      self._assert_nombre_unique(uow, data.nombre)
      ingrediente = Ingredientes.model_validate(data)
      uow.ingredientes.add(ingrediente)
      
      result = IngredientePublic.model_validate(ingrediente)
      return result
    
  def get_all(self, offset: int = 0, limit: int = 100) -> IngredienteList:
    with IngredienteUnitOfWork(self._session) as uow:
      ingredientes = uow.ingredientes.get_active(offset, limit)
      total = uow.ingredientes.count()
      
      result = IngredienteList(
        total=total,
        data=[IngredientePublic.model_validate(i) for i in ingredientes]
      )
      return result
    
  def get_by_id(self, ingrediente_id: int) -> IngredientePublic:
    with IngredienteUnitOfWork(self._session) as uow:
      ingrediente = self._get_or_404(uow, ingrediente_id)
      result = IngredientePublic.model_validate(ingrediente)
      return result
    
  def update(self, ingrediente_id: int, data: IngredienteUpdate) -> IngredientePublic:
    with IngredienteUnitOfWork(self._session) as uow:
      ingrediente = self._get_or_404(uow, ingrediente_id)
      
      if data.nombre and data.nombre != ingrediente.nombre:
        self._assert_nombre_unique(uow, data.nombre)
      
      ingrediente_data = data.model_dump(exclude_unset=True)
      for key, value in ingrediente_data.items():
        setattr(ingrediente, key, value)
      
      uow.ingredientes.update(ingrediente)
      
      result = IngredientePublic.model_validate(ingrediente)
      return result
    
  def soft_delete(self, ingrediente_id: int) -> None:
    with IngredienteUnitOfWork(self._session) as uow:
      if not uow.ingredientes.soft_delete(ingrediente_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Ingrediente no encontrado")
    