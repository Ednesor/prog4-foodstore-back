from sqlmodel import Session, select
from app.core.repository import BaseRepository
from app.modules.categoria.models import Categoria
from datetime import datetime

class CategoriaRepository(BaseRepository[Categoria]):
  def __init__(self, session: Session) -> None:
    super().__init__(session, Categoria)
  
  def get_by_nombre(self, nombre: str) -> Categoria | None:
    return self.session.exec(select(Categoria).where(Categoria.nombre == nombre, Categoria.is_active == True)).first()
  
  def get_active(self, offset: int = 0, limit: int = 100) -> list[Categoria]:
    return self.session.exec(select(Categoria).where(Categoria.is_active == True).offset(offset).limit(limit)).all()
  
  def get_by_id(self, categoria_id: int) -> Categoria | None:
    return self.session.exec(select(Categoria).where(Categoria.id == categoria_id)).first()
  
  def count(self) -> int:
    return len(self.session.exec(
        select(Categoria).where(Categoria.is_active == True)
    ).all())
  
  def soft_delete(self, categoria_id: int) -> bool:
    categoria = self.get_by_id(categoria_id)
    if categoria:
      categoria.deleted_at = datetime.now()
      categoria.is_active = False
      self.session.add(categoria)
      self.session.flush()
      return True
    return False