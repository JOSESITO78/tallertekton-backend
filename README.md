# TallerTekton — Backend Django (ES)

Backend **monolítico** en **Django 5**: autenticación, CRUD con templates, **API mínima (JSON)**, vista **imprimible (PDF)** y **exportación CSV**.  
Proyecto en español con estructura **nucleo/** (proyecto) y **taller/** (app).

---

## 1) Requisitos
- Python **3.11**
- pip y PowerShell (Windows)
- SQLite (incluida con Django)

---

## 2) Instalación (Windows PowerShell)

```powershell
# 1) Crear y activar entorno
py -3.11 -m venv .venv
.\.venv\Scripts\activate

# 2) Instalar dependencias
pip install -r requirements.txt    # o: pip install "Django>=5,<6"

# 3) Migraciones y usuario admin
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser    # Usuario/clave de demo

# 4) Ejecutar
python manage.py runserver
```

**Salida esperada (resumen):**
- `makemigrations` → `Migrations for 'taller': 0001_initial.py`  
- `migrate` → líneas `... OK` (contenttypes, auth, sessions, taller)  
- `runserver` → `Starting development server at http://127.0.0.1:8000/`

---

## 3) Ajustes clave (para verificar)

### `nucleo/settings.py`
```python
INSTALLED_APPS = [
  'django.contrib.admin','django.contrib.auth','django.contrib.contenttypes',
  'django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles',
  'taller',  # ← app en español
]

TEMPLATES = [{
  'BACKEND': 'django.template.backends.django.DjangoTemplates',
  'DIRS': [BASE_DIR / 'taller' / 'templates'],
  'APP_DIRS': True,
  'OPTIONS': {'context_processors':[
    'django.template.context_processors.request',
    'django.contrib.auth.context_processors.auth',
    'django.contrib.messages.context_processors.messages',
  ]},
}]

LOGIN_URL='login'
LOGIN_REDIRECT_URL='panel'
LOGOUT_REDIRECT_URL='login'
TIME_ZONE='America/Lima'
LANGUAGE_CODE='es'
```

### `nucleo/urls.py` (rutas completas)
```python
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from taller import views

urlpatterns = [
  path('admin/', admin.site.urls),
  path('login/',  auth_views.LoginView.as_view(template_name='login.html'), name='login'),
  path('logout/', auth_views.LogoutView.as_view(), name='logout'),

  path('', views.panel, name='panel'),

  path('clientes/', views.ClientesLista.as_view(), name='clientes_lista'),
  path('clientes/nuevo/', views.ClienteCrear.as_view(), name='clientes_crear'),

  path('dispositivos/', views.DispositivosLista.as_view(), name='dispositivos_lista'),
  path('dispositivos/nuevo/<int:cliente_id>/', views.dispositivo_crear, name='dispositivo_crear'),

  path('ordenes/', views.OrdenesLista.as_view(), name='ordenes_lista'),
  path('ordenes/nueva/<int:dispositivo_id>/', views.orden_crear, name='orden_crear'),
  path('ordenes/<int:pk>/', views.orden_detalle, name='orden_detalle'),
  path('ordenes/<int:pk>/estado/', views.orden_cambiar_estado, name='orden_cambiar_estado'),
  path('ordenes/<int:pk>/imprimir/', views.orden_imprimir, name='orden_imprimir'),

  path('ordenes/exportar/csv/', views.ordenes_exportar_csv, name='ordenes_exportar_csv'),

  path('api/ordenes/', views.api_ordenes, name='api_ordenes'),
  path('api/ordenes/<int:pk>/', views.api_orden_detalle, name='api_orden_detalle'),

  path('healthz/', views.healthz, name='healthz'),
]
```

---

## 4) Modelo de datos (ER)

Relaciones y entidades principales:
- **Cliente (1) → Dispositivo (N)**
- **Dispositivo (1) → OrdenTrabajo (N)**
- **OrdenTrabajo (1) → Bitacora (N)**
- `OrdenTrabajo.abierta_por` → User
- `Bitacora.creado_por` → User

> Ver **diagrama_bd.png** incluido.

---

## 5) Endpoints

### Web (templates; requieren login)
- `/` → **Panel** (contadores)
- `/clientes/` (lista), `/clientes/nuevo/` (crear)
- `/dispositivos/` (lista), `/dispositivos/nuevo/<cliente_id>/` (crear → redirige a nueva orden)
- `/ordenes/` (lista)  
  `/ordenes/nueva/<dispositivo_id>/` (crear)  
  `/ordenes/<id>/` (detalle: notas + cambio estado)  
  `/ordenes/<id>/imprimir/` (formato imprimible → PDF)
- **Exportación:** `/ordenes/exportar/csv/` (descarga `ordenes.csv`)

### API mínima (JSON)
- `GET /api/ordenes` → lista de órdenes  
- `GET /api/ordenes/<id>` → detalle  
- `PUT /api/ordenes/<id>` → actualización parcial (`estado`, `costo_final`)

### Healthcheck
- `GET /healthz` → `{"status":"ok"}`

---

## 6) Guion de validación (smoke test)

1. `GET /healthz` → `{"status":"ok"}`  
2. Login en `/login/` con admin.  
3. `/clientes/` → **+ Nuevo cliente**.  
4. En la fila del cliente → **+ Dispositivo** → guardar → redirige a **/ordenes/nueva/<id>/**.  
5. Crear **Orden** (problema, diagnóstico, estimado).  
6. **Detalle**: agregar **nota** y cambiar **estado** a “Listo” o “Entregado”.  
7. `/ordenes/` → **Exportar CSV** (archivo `ordenes.csv`).  
8. `/ordenes/<id>/imprimir/` → “Guardar como PDF”.  
9. `GET /api/ordenes` y `GET /api/ordenes/<id>` (JSON ok).  
10. `PUT /api/ordenes/<id>`:
    ```powershell
    curl -X PUT -H "Content-Type: application/json" ^
         -d "{""estado"":""E"",""costo_final"":120.50}" ^
         http://127.0.0.1:8000/api/ordenes/1/
    ```

---

## 7) Consideraciones de entrega
- **SQLite** por simplicidad (archivo `db.sqlite3`).  
- **Bootstrap por CDN** (sin build).  
- **/healthz** para chequeo rápido.  
- **Rutas y nombres** en español (app `taller`, proyecto `nucleo`).

---

## 8) Créditos
Proyecto de práctica — módulo Backend. Autor: *[tu nombre]*.
