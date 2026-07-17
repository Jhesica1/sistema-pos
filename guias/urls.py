from django.urls import path
from . import views

app_name = 'guias'

urlpatterns = [
    # Clientes
    path('clientes/', views.clientes_list, name='clientes_list'),
    path('clientes/nuevo/', views.cliente_create, name='cliente_create'),
    path('clientes/<int:id>/editar/', views.cliente_edit, name='cliente_edit'),
    
    # Guías
    path('', views.guias_list, name='guias_list'),
    path('nueva/', views.guia_create, name='guia_create'),
    path('<int:id>/', views.guia_detail, name='guia_detail'),
    path('<int:id>/editar/', views.guia_edit, name='guia_edit'),
    path('<int:id>/anular/', views.guia_anular, name='guia_anular'),
    path('<int:id>/eliminar/', views.guia_delete, name='guia_delete'),
    
    # PDF en rollo
    path('<int:id>/rollo/', views.ver_pdf_rollo, name='guia_rollo'),
    path('<int:id>/rollo/descargar/', views.descargar_pdf_rollo, name='guia_rollo_descargar'),
    
    # API
    path('api/buscar-cliente/', views.buscar_cliente, name='buscar_cliente'),
    # PDF
    path('<int:id>/pdf/', views.ver_pdf_guia, name='guia_pdf'),
    path('<int:id>/pdf/descargar/', views.descargar_pdf_guia, name='guia_pdf_descargar'),
]