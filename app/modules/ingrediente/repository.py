from sqlmodel import Session, select
from app.modules.ingrediente.models import Ingredientes
from app.core.repository import BaseRepository
from datetime import datetime

class IngredienteRepository(BaseRepository[Ingredientes]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Ingredientes)
    
    def get_by_nombre(self, nombre: str) -> Ingredientes | None:
        return self.session.exec(select(Ingredientes).where(Ingredientes.nombre == nombre, Ingredientes.is_active == True)).first()
    
    def get_active(self, offset: int = 0, limit: int = 100) -> list[Ingredientes]:
        return self.session.exec(select(Ingredientes).where(Ingredientes.is_active == True).offset(offset).limit(limit)).all()
    
    def get_by_id(self, ingrediente_id: int) -> Ingredientes | None:
        return self.session.exec(select(Ingredientes).where(Ingredientes.id == ingrediente_id)).first()
    
    def count(self) -> int:
      return len(self.session.exec(
        select(Ingredientes).where(Ingredientes.is_active == True)
      ).all())
      
    def soft_delete(self, ingrediente_id: int) -> bool:
      ingrediente = self.get_by_id(ingrediente_id)
      if ingrediente:
        ingrediente.deleted_at = datetime.now()
        ingrediente.is_active = False
        self.session.add(ingrediente)
        self.session.flush()
        return True
      return False