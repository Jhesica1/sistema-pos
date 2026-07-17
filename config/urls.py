from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render

def home(request):
    return render(request, 'base.html')

urlpatterns = [
    path('admin/', admin.site.urls),  # Opcional: puedes quitarlo si no quieres
    path('', home, name='home'),
    path('guias/', include('guias.urls')),
    path('', include('pwa.urls')),
]