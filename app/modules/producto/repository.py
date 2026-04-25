from sqlmodel import Session, select
from app.core.repository import BaseRepository
from app.modules.producto.models import Producto
from datetime import datetime
from app.modules.producto.links import CategoriaProductoLink, ProductoIngredienteLink

class ProductoRepository(BaseRepository[Producto]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Producto)
    
    def get_by_nombre(self, nombre: str) -> Producto | None:
        return self.session.exec(select(Producto).where(Producto.nombre == nombre, Producto.is_active == True)).first()
    
    def get_active(self, offset: int = 0, limit: int = 100) -> list[Producto]:
        return self.session.exec(select(Producto).where(Producto.is_active == True).offset(offset).limit(limit)).all()
    
    def get_by_id(self, producto_id: int) -> Producto | None:
        return self.session.exec(select(Producto).where(Producto.id == producto_id)).first()
    
    def count(self) -> int:
      return len(self.session.exec(
        select(Producto).where(Producto.is_active == True)
      ).all())
      
    def get_by_categoria(self, categoria_id: int, offset: int = 0, limit: int = 100) -> list[Producto]:
      stmt = select(Producto).join(
        CategoriaProductoLink, 
        Producto.id == CategoriaProductoLink.producto_id
      ).where(
        CategoriaProductoLink.categoria_id == categoria_id
      ).where(Producto.is_active == True).offset(offset).limit(limit)
      return self.session.exec(stmt).all()  
    
    def get_by_ingrediente(self, ingrediente_id: int, offset: int = 0, limit: int = 100) -> list[Producto]:
      stmt = select(Producto).join(
        ProductoIngredienteLink,
        Producto.id == ProductoIngredienteLink.producto_id
      ).where(
        ProductoIngredienteLink.ingrediente_id == ingrediente_id
      ).where(Producto.is_active == True).offset(offset).limit(limit)
      return self.session.exec(stmt).all()
    
    def soft_delete(self, producto_id: int) -> bool:
      producto = self.get_by_id(producto_id)
      if producto:
        producto.deleted_at = datetime.now()
        producto.is_active = False
        self.session.add(producto)
        self.session.flush()
        return True
      return False