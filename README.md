# FoodStore API — Backend

API REST desarrollada con FastAPI para la gestión de un sistema de restaurante.

---

## 1. Arquitectura

Se optó por una **arquitectura modular basada en features**, donde cada dominio del negocio (categoría, producto, ingrediente) constituye un módulo independiente.

### Estructura del proyecto

```
backend/
├── main.py                    # Punto de entrada, configuración de FastAPI
└── app/
    ├── core/                  # Compartido por todos los módulos
    │   ├── config.py          # Configuración (settings)
    │   ├── database.py        # Conexión a PostgreSQL
    │   ├── repository.py      # Repository base genérico
    │   └── unit_of_work.py    # Unit of Work base
    └── modules/
        ├── categoria/
        ├── producto/
        └── ingrediente/
```

Cada módulo contiene su propia lógica de negocio:

- **models.py** — Definición de entidades
- **schemas.py** — Schemas de validación (Pydantic/SQLModel)
- **repository.py** — Acceso a datos
- **service.py** — Lógica de negocio
- **router.py** — Endpoints
- **unit_of_work.py** — Coordinación de repositorios

### Justificación

Esta arquitectura permite que cada equipo de desarrollo trabaje en un módulo sin afectar a los demás. Además, facilita la escalabilidad: agregar un nuevo módulo es copiar la estructura existente.

El patrón **Repository** centraliza el acceso a datos; el **Unit of Work** maneja transacciones de forma segura.

---

## 2. Módulos implementados

### Categoría

Representa las categorías del menú. Soporta **autorreferencia**: una categoría puede tener una categoría padre (subcategoría) y múltiples hijos.

Relaciones:
- `parent` / `children`: autoreferencia
- `productos`: relación muchos a muchos

### Ingrediente

Almacena los ingredientes disponibles. Cada ingrediente puede标记 como alergeno (`es_alergeno`).

Relaciones:
- `productos`: relación muchos a muchos

### Producto

Entidad central del sistema. Representa los platos o productos del restaurante.

Relaciones:
- `categorias`: muchos a muchos
- `ingredientes`: muchos a muchos

Cada producto tiene stock (`stock_cantidad`), precio base y un flag de disponibilidad.

---

## 3. Modelado de datos

Se utiliza **SQLModel**, que combina Pydantic y SQLAlchemy en un solo sistema de tipos.

### Modelo base

Todas las entidades heredan de `BaseModel`, que define los campos comunes:

```python
class BaseModel(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    deleted_at: Optional[datetime] = Field(default=None)
    is_active: bool = Field(default=True)
```

Esto permite **soft delete**: en lugar de borrar registros, se marca `is_active = False` y se registra `deleted_at`.

### Relaciones y back_populates

SQLModel utiliza `Relationship` y `back_populates` para vincular entidades:

```python
class Categoria(BaseModel, table=True):
    productos: List["Producto"] = Relationship(
        back_populates="categorias",
        link_model=CategoriaProductoLink
    )
```

`back_populates` indica el nombre del atributo counterpart en la otra clase, permitiendo acceso bidireccional: `categoria.productos` y `producto.categorias`.

### Relaciones muchos a muchos

Se resolvieron con **tablas de enlace explícitas**. Por ejemplo:

```python
class CategoriaProductoLink(SQLModel, table=True):
    __tablename__ = "categoria_producto_link"
    categoria_id: int = Field(
        sa_column=Column(Integer, ForeignKey("categorias.id", ondelete="CASCADE"), primary_key=True)
    )
    producto_id: int = Field(
        sa_column=Column(Integer, ForeignKey("productos.id", ondelete="CASCADE"), primary_key=True)
    )
    es_principal: bool = Field(default=False)
```

La base de datos fue **proporcionada por los profesores**. Las tablas ya existían; SQLModel las mapea automáticamente mediante `SQLModel.metadata.create_all(bind=engine)` en el lifespan de FastAPI.

---

## 4. Endpoints y lógica

### Annotated + Query

FastAPI permite documentar parámetros con `Annotated` y `Query` para validación:

```python
@router.get("/", response_model=ProductoList)
def list_productos(
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    service: ProductoService = Depends(get_producto_service)
):
    return service.get_all(offset, limit)
```

- `Query(ge=0)` valida que offset sea >= 0
- `Query(ge=1, le=200)` limita el resultado a entre 1 y 200 registros
- `Annotated` agrega metadatos de tipo para el documento OpenAPI

### Manejo de errores con HTTPException

```python
def _get_or_404(self, uow: ProductoUnitOfWork, producto_id: int):
    producto = uow.productos.get_by_id(producto_id)
    if not producto:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return producto
```

Se reutiliza este patrón en todos los servicios: si no se encuentra el recurso, se lanza un 404.

### Códigos de estado

| Código | Uso |
|--------|-----|
| 200 | OK por defecto |
| 201 | Creación exitosa (`POST`) |
| 204 | Eliminación exitosa (`DELETE`) |
| 404 | Recurso no encontrado |
| 409 | Conflicto (ej: nombre duplicado) |

---

## 5. Persistencia

### PostgreSQL

La conexión se configura en `database.py`:

```python
engine = create_engine(settings.DATABASE_URL, echo=True)

def get_session():
    with Session(engine) as session:
        yield session
```

El `echo=True` imprime SQL generado en consola para debugging.

### Visualización

Las tablas se reflejan automáticamente en herramientas como **pgAdmin** o **DBeaver**. Los nombres de tabla coinciden con `__tablename__` definido en cada modelo:

- `categorias`
- `productos`
- `ingredientes`
- `categoria_producto_link`
- `producto_ingrediente_link`

---

## Resumen

| Aspecto | Tecnología |
|---------|-----------|
| Framework | FastAPI |
| ORM | SQLModel |
| Base de datos | PostgreSQL |
| Patrones | Repository, Unit of Work |
| Arquitectura | Modular por features |
