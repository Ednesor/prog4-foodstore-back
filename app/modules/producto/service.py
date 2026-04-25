from fastapi import HTTPException, status
from sqlmodel import Session
from app.modules.producto.models import Producto
from app.modules.producto.schemas import ProductoPublic, ProductoList, ProductoCreate
from app.modules.producto.unit_of_work import ProductoUnitOfWork

class ProductoService:
  def __init__(self, session: Session) -> None:
    self._session = session
    
  def _get_or_404(self, uow: ProductoUnitOfWork, producto_id: int):
    producto = uow.productos.get_by_id(producto_id)
    if not producto:
      raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return producto
  
  def _assert_nombre_unique(self, uow: ProductoUnitOfWork, nombre: str) -> None:
    if uow.productos.get_by_nombre(nombre):
      raise HTTPException(status.HTTP_409_CONFLICT, detail="Ya existe un producto con ese nombre")
      
  def _get_categoria_or_404(self, uow: ProductoUnitOfWork, categoria_id: int):
    categoria = uow.categorias.get_by_id(categoria_id)
    if not categoria:
      raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Categoría con id {categoria_id} no encontrada")
    return categoria
  
  def _get_ingrediente_or_404(self, uow: ProductoUnitOfWork, ingrediente_id: int):
    ingrediente = uow.ingredientes.get_by_id(ingrediente_id)
    if not ingrediente:
      raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Ingrediente con id {ingrediente_id} no encontrado")
    return ingrediente
  
  def create(self, data: ProductoCreate) -> ProductoPublic:
    with ProductoUnitOfWork(self._session) as uow:
      self._assert_nombre_unique(uow, data.nombre)
      
      producto = Producto.model_validate(data)
      
      # Validar categorías
      if data.categorias_ids:
          for categoria_id in data.categorias_ids:
            categoria = self._get_categoria_or_404(uow, categoria_id)
            producto.categorias.append(categoria)

      if data.ingredientes_ids:
          for ingrediente_id in data.ingredientes_ids:
            ingrediente = self._get_ingrediente_or_404(uow, ingrediente_id)
            producto.ingredientes.append(ingrediente)
      
      uow.productos.add(producto)
      
      result = ProductoPublic.model_validate(producto)
      return result
    
  def get_by_id(self, producto_id: int) -> ProductoPublic:
    with ProductoUnitOfWork(self._session) as uow:
      producto = self._get_or_404(uow, producto_id)
      result = ProductoPublic.model_validate(producto)
      return result
    
  def get_all(self, offset: int = 0, limit: int = 100):
    with ProductoUnitOfWork(self._session) as uow:
      productos = uow.productos.get_active(offset, limit)
      total = uow.productos.count()
      
      result = ProductoList(
        total=total,
        data=[ProductoPublic.model_validate(p) for p in productos]
      )
      return result
    
  def update(self, producto_id: int, data: ProductoCreate) -> ProductoPublic:
    with ProductoUnitOfWork(self._session) as uow:
      producto = self._get_or_404(uow, producto_id)
      
      if data.nombre and data.nombre != producto.nombre:
        self._assert_nombre_unique(uow, data.nombre)
      
      producto_data = data.model_dump(exclude_unset=True)
      for key in ["categorias_ids", "ingredientes_ids"]:
        producto_data.pop(key, None)
      for key, value in producto_data.items():
        setattr(producto, key, value)
      
      # Actualizar categorías
      if data.categorias_ids is not None:
        producto.categorias.clear()
        for categoria_id in data.categorias_ids:
          categoria = self._get_categoria_or_404(uow, categoria_id)
          producto.categorias.append(categoria)
      
      # Actualizar ingredientes
      if data.ingredientes_ids is not None:
        producto.ingredientes.clear()
        for ingrediente_id in data.ingredientes_ids:
          ingrediente = self._get_ingrediente_or_404(uow, ingrediente_id)
          producto.ingredientes.append(ingrediente)
      
      uow.productos.update(producto)
      
      result = ProductoPublic.model_validate(producto)
      return result
    
  def soft_delete(self, producto_id: int) -> None:
    with ProductoUnitOfWork(self._session) as uow:
      if not uow.productos.soft_delete(producto_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
      
  def add_categoria(self, producto_id: int, categoria_id: int) -> bool:
    with ProductoUnitOfWork(self._session) as uow:
        producto = uow.productos.get_by_id(producto_id)
        if not producto:
            return False
        categoria = uow.categorias.get_by_id(categoria_id)
        if not categoria:
            return False
        producto.categorias.append(categoria)
        uow._session.add(producto)
        uow._session.flush()
        return True
      
  def add_ingrediente(self, producto_id: int, ingrediente_id: int) -> bool:
    with ProductoUnitOfWork(self._session) as uow:
        producto = uow.productos.get_by_id(producto_id)
        if not producto:
            return False
        ingrediente = uow.ingredientes.get_by_id(ingrediente_id)
        if not ingrediente:
            return False
        producto.ingredientes.append(ingrediente)
        uow._session.add(producto)
        uow._session.flush()
        return True
      
  def get_by_categoria(self, categoria_id: int) -> list[ProductoPublic]:
    with ProductoUnitOfWork(self._session) as uow:
        productos = uow.productos.get_by_categoria(categoria_id)
        return [ProductoPublic.model_validate(p) for p in productos]
  def get_by_ingrediente(self, ingrediente_id: int) -> list[ProductoPublic]:
    with ProductoUnitOfWork(self._session) as uow:
        productos = uow.productos.get_by_ingrediente(ingrediente_id)
        return [ProductoPublic.model_validate(p) for p in productos]