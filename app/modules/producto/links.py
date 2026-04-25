from sqlmodel import Field, Column, Integer, ForeignKey, SQLModel

class CategoriaProductoLink(SQLModel, table=True):
  __tablename__ = "categoria_producto_link"
  id: int | None = Field(default=None, primary_key=False)
  categoria_id: int = Field(sa_column=Column(Integer, ForeignKey("categorias.id", ondelete="CASCADE"), primary_key=True, nullable=False))
  producto_id: int = Field(sa_column=Column(Integer, ForeignKey("productos.id", ondelete="CASCADE"), primary_key=True, nullable=False))
  es_principal: bool = Field(default=False)
    
class ProductoIngredienteLink(SQLModel, table=True):
  __tablename__ = "producto_ingrediente_link"
  id: int | None= Field(default=None, primary_key=False)
  ingrediente_id: int = Field(sa_column=Column(Integer, ForeignKey("ingredientes.id", ondelete="CASCADE"), primary_key=True, nullable=False))
  producto_id: int = Field(sa_column=Column(Integer, ForeignKey("productos.id", ondelete="CASCADE"), primary_key=True, nullable=False))
  es_removible: bool = Field(default=False)