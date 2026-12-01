# Calculadora de Crianza Pokémon (Batos)

Aplicación web que, dado un Pokémon, una habilidad y un conjunto de movimientos deseados, sugiere **parejas de crianza** válidas para obtener una cría con esas características. El backend está hecho en Python con Flask y consulta una base de datos PostgreSQL.

> Este repositorio es una **muestra del código**: no incluye la base de datos, los datos de Pokémon ni la configuración necesaria para ejecutarlo.

## Qué incluye

- Selectores dinámicos de Pokémon, habilidad y movimientos, que se actualizan al elegir cada opción (peticiones asíncronas con `fetch`).
- Búsqueda de parejas de crianza compatibles con lo seleccionado.
- API JSON con tres rutas: movimientos, habilidades y crianza de un Pokémon.
- Capa de acceso a datos con SQLAlchemy sobre PostgreSQL, con consultas que combinan varias tablas de dos esquemas (`proyecto` y `aux`).

## Tecnologías

- **Python 3 / Flask**
- **SQLAlchemy** (ORM) y **PostgreSQL** (`psycopg2`)
- **HTML, CSS y JavaScript**

## Estructura del proyecto

```
app.py              # Rutas de Flask y API JSON
database/db.py      # Conexión, modelos SQLAlchemy y consultas (incluye la búsqueda de parejas)
templates/          # Plantillas HTML (Jinja2)
static/css/         # Estilos
static/js/          # Selectores y buscador (JavaScript)
requirements.txt    # Dependencias de Python
```

## API

| Ruta                                | Descripción                                                |
| ----------------------------------- | ---------------------------------------------------------- |
| `GET /api/movimientos/<id>`         | Movimientos de un Pokémon                                  |
| `GET /api/habilidades/<id>`         | Habilidades de un Pokémon                                  |
| `GET /api/crianza/<id>`             | Parejas de crianza (parámetros `habilidad` y `movimiento`) |

## Decisiones de diseño

- **Credenciales fuera del código:** la conexión a la base se arma con variables de entorno.
- **Dos esquemas de base de datos:** los modelos separan las tablas base del proyecto (`proyecto`) de las auxiliares (`aux`).
- **Frontend desacoplado:** el JavaScript consume la API JSON y no depende de la lógica del servidor.

## Mi aporte y créditos

Proyecto grupal del curso Bases de Datos (Universidad de Chile, 2026).

- **Mi parte:** el backend en Flask (`app.py`), la capa de acceso a datos con SQLAlchemy (`database/db.py`: conexión, modelos y consultas) y parte del JavaScript de los selectores.
- **Vistas HTML:** las desarrolló mi compañera de grupo.
- **Base de datos:** el esquema y los datos de las tablas fueron creados por mi grupo.
- **Lógica de crianza:** se desarrolló con apoyo de una herramienta de IA. Entiendo el proceso completo y puedo explicarlo.

Pokémon es una marca de Nintendo, Game Freak y Creatures Inc. Este es un proyecto académico sin fines comerciales.

## Autor

Andres Donoso — [GitHub](https://github.com/Andriuuwu) · [LinkedIn](https://www.linkedin.com/in/andres-donoso-847304453/)
