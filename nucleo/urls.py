from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from taller import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Autenticación
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # App (panel y CRUD)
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

    # Exportación
    path('ordenes/exportar/csv/', views.ordenes_exportar_csv, name='ordenes_exportar_csv'),

    # API mínima
    path('api/ordenes/', views.api_ordenes, name='api_ordenes'),
    path('api/ordenes/<int:pk>/', views.api_orden_detalle, name='api_orden_detalle'),

    # Healthcheck
    path('healthz/', views.healthz, name='healthz'),
]

