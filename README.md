# OsteoLab — Anatomía interactiva con Django REST Framework

Proyecto de Evaluación N.° 4 (Programación Back End). Permite consultar un catálogo interactivo de
huesos del cuerpo humano y aprender sobre su ubicación y función.

## Tecnologías
- Django REST Framework
- Simple JWT (autenticación con usuario y contraseña)
- Django Guardian (permisos a nivel de objeto)
- Documentación automática: drf-spectacular (`/api/docs/`)

## Instalación local

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations huesos
python manage.py migrate
python manage.py cargar_huesos
python manage.py createsuperuser
python manage.py runserver
```

Abre http://127.0.0.1:8000/ para OsteoLab, la interfaz didáctica 2D, y http://127.0.0.1:8000/api/docs/ para la documentación.

Para correr los tests: `python manage.py test huesos`

## Acceso
En OsteoLab, pulsa **Crear cuenta** para abrir el formulario de registro e ingresar un nombre de
usuario y una contraseña, que debes confirmar. Las contraseñas deben cumplir las validaciones de Django (mínimo 8 caracteres).
Al crear la cuenta, la sesión se inicia automáticamente. Si el usuario ya existe, vuelve al formulario
de **Iniciar sesión**; para crear otra cuenta, elige un nombre distinto. No requiere Google Cloud ni una API externa.
El modelo muestra los huesos del catálogo; al seleccionar uno en la lista, la miniatura vuela hasta
su ubicación en el modelo grande, donde queda resaltado. Busca por nombre o región en el catálogo.
La ficha muestra el nombre latino, región y descripción del hueso seleccionado. La interfaz se centra
en la exploración anatómica; la gestión de esqueletos sigue disponible únicamente a través de la API.

## Endpoints

| Método | Ruta | Descripción | Acceso |
|---|---|---|---|
| POST | `/api/auth/register/` | Crea una cuenta. Body: `{"username": "...", "password": "..."}`. Devuelve `access` y `refresh` | Público |
| POST | `/api/auth/token/` | Inicia sesión. Body: `{"username": "...", "password": "..."}`. Devuelve `access` y `refresh` | Público |
| POST | `/api/auth/token/refresh/` | Renueva el access token. Body: `{"refresh": "..."}` | Público |
| GET | `/api/huesos/` | Lista el catálogo de huesos | Autenticado |
| GET | `/api/huesos/?region=craneo` | Filtra por región (craneo, columna, tronco, superior, inferior) | Autenticado |
| GET | `/api/huesos/{id}/` | Detalle de un hueso | Autenticado |
| GET | `/api/esqueletos/` | Esqueletos propios y compartidos | Autenticado |
| POST | `/api/esqueletos/` | Crea un esqueleto. Body: `{"nombre": "..."}` | Autenticado |
| GET | `/api/esqueletos/{id}/` | Detalle con sus huesos | Guardian: ver |
| PUT/PATCH | `/api/esqueletos/{id}/` | Edita el nombre | Guardian: editar |
| DELETE | `/api/esqueletos/{id}/` | Borra el esqueleto | Guardian: borrar (dueño) |
| GET | `/api/esqueletos/{id}/items/` | Lista huesos del esqueleto | Guardian: ver |
| POST | `/api/esqueletos/{id}/items/` | Agrega hueso. Body: `{"hueso": 1, "x": 150, "y": 45, "rotacion": 0}` | Guardian: editar |
| POST | `/api/esqueletos/{id}/compartir/` | Comparte. Body: `{"username": "correo", "permiso": "ver" o "editar"}` | Solo dueño |

Todas las rutas autenticadas requieren el header `Authorization: Bearer <access>`.

## Flujo de prueba rápido
1. Crea una cuenta desde la interfaz o llama a `/api/auth/register/`.
2. Usa el `access` en el header de las demás llamadas.
3. Crea un esqueleto, agrega huesos y comparte con otro usuario.

## Despliegue en Render
1. Sube el repo a GitHub (incluye la carpeta `huesos/migrations` y `render.yaml`).
2. En Render, selecciona **New > Blueprint** y conecta este repositorio en la rama `main`.
3. Al sincronizar el Blueprint, completa `DATABASE_URL` con la *Internal Database URL* de una base PostgreSQL. `ALLOWED_HOSTS` ya está configurado para `osteolab.onrender.com`; si usas un dominio personalizado, actualízalo en `render.yaml` (sin `https://`).
4. El Blueprint genera `DJANGO_SECRET_KEY`, configura `DEBUG=False`, instala dependencias, ejecuta las migraciones y carga el catálogo.
5. Crea un superusuario desde la shell de Render: `python manage.py createsuperuser`.

El servicio web está configurado en el plan gratuito y puede quedar inactivo temporalmente cuando no recibe tráfico. El Blueprint no crea una base de datos para evitar cargos o pérdida de datos inesperados; debes crearla y proporcionar su URL. Las bases PostgreSQL gratuitas de Render expiran a los 30 días, así que para conservar datos usa un plan o proveedor con persistencia adecuada.

## Estructura
```
config/            Settings, URLs y WSGI
huesos/
  models.py        Hueso, Esqueleto, ItemEsqueleto
  serializers.py   Serializers DRF
  views.py         Registro, ViewSets, acción de compartir
  permissions.py   Permisos Guardian a nivel de objeto
  management/commands/cargar_huesos.py  Carga el catálogo
  tests.py         Pruebas de API y permisos
templates/index.html  Interfaz 2D (SVG)
```
