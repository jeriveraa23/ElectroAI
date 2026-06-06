# ElectroAI

Sistema inteligente de búsqueda de productos y recomendaciones de ventas para distribuidoras de electrónicos. Combina embeddings semánticos de Google Gemini con filtrado colaborativo para ayudar a equipos de ventas a encontrar productos y sugerir compras personalizadas por cliente.

## Características

- **Búsqueda semántica de productos** — Consultas en lenguaje natural usando embeddings de Google Gemini
- **Recomendaciones por cliente** — Filtrado colaborativo basado en historial de compras
- **Carga automática de datos** — Ingesta desde archivos Excel al arranque
- **Arquitectura contenedorizada** — Despliegue con un solo comando via Docker Compose

## Stack tecnológico

| Capa | Tecnología |
|------|------------|
| Backend | FastAPI 0.111 + Python 3.11 |
| Base de datos | PostgreSQL 15 + SQLAlchemy 2.0 |
| IA / Embeddings | Google Gemini (`models/gemini-embedding-2`) |
| Frontend | HTML / CSS / JavaScript vanilla |
| Servidor web | Nginx (Alpine) |
| Orquestación | Docker Compose |

## Estructura del proyecto

```
ElectroAI/
├── api/
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py            # Configuración y variables de entorno
│   │   │   ├── database.py          # Conexión PostgreSQL
│   │   │   └── data_loader.py       # Ingesta de archivos Excel
│   │   ├── models/
│   │   │   ├── product.py           # ORM y esquemas de productos
│   │   │   └── client.py            # ORM y esquemas de pedidos/clientes
│   │   ├── services/
│   │   │   ├── embedding_service.py      # Generación y búsqueda de embeddings
│   │   │   └── recommendation_service.py # Filtrado colaborativo
│   │   └── routers/
│   │       ├── health.py            # Health check
│   │       ├── products.py          # Búsqueda de productos
│   │       └── clients.py           # Recomendaciones por cliente
│   ├── data/
│   │   ├── init.sql                 # Script de inicialización de la BD
│   │   ├── productos.xlsx           # Catálogo de productos (~500)
│   │   └── pedidos.xlsx             # Historial de pedidos
│   ├── main.py                      # Entry point de la API
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html                   # Interfaz de usuario
│   ├── js/app.js                    # Lógica del cliente
│   ├── css/styles.css               # Estilos
│   └── Dockerfile                   # Configuración Nginx
├── docker-compose.yml
└── .env                             # Variables de entorno (no incluido en repo)
```

## Requisitos previos

- [Docker](https://www.docker.com/) y Docker Compose
- Una API key de Google Gemini ([obtenerla aquí](https://aistudio.google.com/app/apikey))
- Archivos `productos.xlsx` y `pedidos.xlsx` en `api/data/`

## Configuración

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
# Google Gemini
GOOGLE_API_KEY=tu_api_key_aqui
EMBEDDING_MODEL=models/gemini-embedding-2

# PostgreSQL
POSTGRES_USER=electroai
POSTGRES_PASSWORD=electroai_pass
POSTGRES_DB=electroai_db
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

DATABASE_URL=postgresql://electroai:electroai_pass@postgres:5432/electroai_db

# Datos
DATA_PATH=/app/data
```

## Instalación y ejecución

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/electroai.git
cd electroai

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu GOOGLE_API_KEY

# Levantar todos los servicios
docker compose up --build
```

Una vez levantado:

| Servicio | URL |
|----------|-----|
| Frontend | http://localhost |
| API (docs) | http://localhost:8000/docs |
| API (redoc) | http://localhost:8000/redoc |

> Los embeddings de los ~500 productos se generan en segundo plano al arranque. La búsqueda semántica estará disponible una vez completado este proceso (puede tardar algunos minutos por los rate limits de la API de Google).

## API

### `GET /health`
Verifica el estado del sistema y del servicio de embeddings.

```json
{
  "status": "ok",
  "embeddings_ready": true
}
```

---

### `POST /products/search`
Búsqueda semántica de productos por descripción en lenguaje natural.

**Body:**
```json
{
  "query": "cable de red cat6",
  "top_k": 5
}
```

**Respuesta:**
```json
[
  {
    "plu": "12345",
    "descripcion": "CABLE UTP CAT6 X METRO",
    "proveedor": "PROVEEDOR A",
    "similitud": 0.92
  }
]
```

---

### `GET /clients`
Lista todos los NITs de clientes con historial de pedidos.

```json
["900123456", "800234567", ...]
```

---

### `GET /clients/{nit}/suggested-sale`
Genera recomendaciones de productos para un cliente usando filtrado colaborativo.

**Respuesta:**
```json
{
  "nit": "900123456",
  "similar_clients_count": 12,
  "recommendations": [
    {
      "plu": "67890",
      "descripcion": "ADAPTADOR HDMI A VGA",
      "proveedor": "PROVEEDOR B",
      "clients_count": 8
    }
  ]
}
```

## Cómo funciona

### Búsqueda semántica

1. Al iniciar, los productos se vectorizan con `models/gemini-embedding-2` y se almacenan en PostgreSQL como arrays JSON.
2. Cuando el usuario escribe una consulta, esta también se vectoriza con el mismo modelo.
3. Se calcula la **similitud coseno** entre el vector de la consulta y todos los vectores de productos.
4. Se devuelven los 5 productos con mayor similitud.

La generación de embeddings usa lotes de 5 productos con pausas de 6 segundos entre lotes y backoff exponencial (desde 15s) para manejar los rate limits de la API.

### Recomendaciones por filtrado colaborativo

1. Se identifican todos los productos que el cliente objetivo ha comprado.
2. Se buscan **clientes similares**: aquellos que compraron al menos un producto en común.
3. Se cuentan cuántos de esos clientes similares compraron cada producto que el objetivo aún no tiene.
4. Se devuelven los 10 productos más frecuentes entre los clientes similares.

## Formato de los archivos de datos

### `productos.xlsx`

| Columna | Descripción |
|---------|-------------|
| `PLU` | Código único del producto |
| `Descripcion` | Nombre/descripción del producto |
| `Proveedor` | Nombre del proveedor |

### `pedidos.xlsx`

| Columna | Descripción |
|---------|-------------|
| `NitCli` | NIT del cliente |
| `Refer` | Referencia/PLU del producto |
| `Cantidad` | Unidades pedidas |
| `ValorTotal` | Valor total del pedido |
| `Estado` | Estado del pedido |

## Desarrollo local (sin Docker)

```bash
# Base de datos
docker run -d \
  --name electroai-db \
  -e POSTGRES_USER=electroai \
  -e POSTGRES_PASSWORD=electroai_pass \
  -e POSTGRES_DB=electroai_db \
  -p 5432:5432 \
  postgres:15-alpine

# Backend
cd api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend (cualquier servidor estático)
cd frontend
npx serve .
```

## Variables de entorno de referencia

| Variable | Descripción | Requerida |
|----------|-------------|-----------|
| `GOOGLE_API_KEY` | API key de Google Gemini | Si |
| `EMBEDDING_MODEL` | Modelo de embeddings a usar | Si |
| `DATABASE_URL` | URL completa de conexión a PostgreSQL | Si |
| `POSTGRES_USER` | Usuario de la base de datos | Si |
| `POSTGRES_PASSWORD` | Contraseña de la base de datos | Si |
| `POSTGRES_DB` | Nombre de la base de datos | Si |
| `POSTGRES_HOST` | Host de PostgreSQL | Si |
| `POSTGRES_PORT` | Puerto de PostgreSQL | No (default: 5432) |
| `DATA_PATH` | Ruta a los archivos Excel | No (default: /app/data) |
