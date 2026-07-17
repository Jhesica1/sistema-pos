from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db import transaction
from django.db.models import Q
from datetime import datetime
from .models import Guia, DetalleCarga, Cliente
from .forms import GuiaForm, DetalleCargaFormSet, ClienteForm, GuiaAnulacionForm
from .pdf_generator import generar_pdf_guia
from .pdf_generator import generar_pdf_guia, generar_pdf_rollo

# ==================== CLIENTES ====================
def clientes_list(request):
    clientes = Cliente.objects.filter(activo=True)
    return render(request, 'guias/clientes_list.html', {'clientes': clientes})

def cliente_create(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente creado exitosamente')
            return redirect('guias:clientes_list')
    else:
        form = ClienteForm()
    return render(request, 'guias/cliente_form.html', {'form': form})

def cliente_edit(request, id):
    cliente = get_object_or_404(Cliente, id=id)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado exitosamente')
            return redirect('guias:clientes_list')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'guias/cliente_form.html', {'form': form, 'cliente': cliente})

# ==================== GUÍAS ====================
def guias_list(request):
    guias = Guia.objects.select_related('cliente').all()
    return render(request, 'guias/guias_list.html', {'guias': guias})

def guia_create(request):
    if request.method == 'POST':
        form = GuiaForm(request.POST)
        formset = DetalleCargaFormSet(request.POST)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                guia = form.save(commit=False)
                # Generar número de guía
                ultima_guia = Guia.objects.order_by('-id').first()
                if ultima_guia:
                    try:
                        num = int(ultima_guia.numero_guia.split('-')[1]) + 1
                    except:
                        num = 1
                else:
                    num = 1
                guia.numero_guia = f'G-{num:06d}'
                guia.save()
                
                # Guardar detalles de carga
                detalles = formset.save(commit=False)
                for detalle in detalles:
                    detalle.guia = guia
                    detalle.save()
                
            messages.success(request, f'Guía {guia.numero_guia} creada exitosamente')
            return redirect('guias:guias_list')
    else:
        form = GuiaForm()
        formset = DetalleCargaFormSet()
        # Generar número de guía preview
        ultima_guia = Guia.objects.order_by('-id').first()
        if ultima_guia:
            try:
                num = int(ultima_guia.numero_guia.split('-')[1]) + 1
            except:
                num = 1
        else:
            num = 1
        form.initial['numero_guia'] = f'G-{num:06d}'
    
    return render(request, 'guias/guia_form.html', {
        'form': form,
        'formset': formset,
        'title': 'Nueva Guía de Transporte'
    })

def guia_detail(request, id):
    guia = get_object_or_404(Guia, id=id)
    total = guia.calcular_total()
    return render(request, 'guias/guia_detail.html', {
        'guia': guia,
        'total': total
    })

def guia_edit(request, id):
    guia = get_object_or_404(Guia, id=id)
    
    if guia.anulado:
        messages.error(request, 'No se puede editar una guía anulada')
        return redirect('guias:guias_list')
    
    if request.method == 'POST':
        form = GuiaForm(request.POST, instance=guia)
        formset = DetalleCargaFormSet(request.POST, instance=guia)
        
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                form.save()
                formset.save()
            
            messages.success(request, f'Guía {guia.numero_guia} actualizada')
            return redirect('guias:guias_list')
    else:
        form = GuiaForm(instance=guia)
        formset = DetalleCargaFormSet(instance=guia)
    
    return render(request, 'guias/guia_form.html', {
        'form': form,
        'formset': formset,
        'title': f'Editar Guía {guia.numero_guia}',
        'guia': guia
    })

def guia_anular(request, id):
    guia = get_object_or_404(Guia, id=id)
    
    if guia.anulado:
        messages.error(request, 'Esta guía ya está anulada')
        return redirect('guias:guias_list')
    
    if request.method == 'POST':
        form = GuiaAnulacionForm(request.POST)
        if form.is_valid():
            guia.anular(form.cleaned_data['motivo'])
            messages.success(request, f'Guía {guia.numero_guia} anulada exitosamente')
            return redirect('guias:guias_list')
    else:
        form = GuiaAnulacionForm()
    
    return render(request, 'guias/guia_anular.html', {
        'guia': guia,
        'form': form
    })

def guia_delete(request, id):
    guia = get_object_or_404(Guia, id=id)
    if guia.anulado:
        guia.delete()
        messages.success(request, 'Guía eliminada')
    else:
        messages.error(request, 'Solo se pueden eliminar guías anuladas')
    return redirect('guias:guias_list')

# ==================== API PARA BUSCAR CLIENTES ====================
def buscar_cliente(request):
    term = request.GET.get('term', '')
    clientes = Cliente.objects.filter(
        Q(razon_social__icontains=term) | Q(nit__icontains=term),
        activo=True
    )[:10]
    
    data = [{
        'id': c.id,
        'nit': c.nit,
        'razon_social': c.razon_social,
        'direccion': c.direccion,
        'telefono': c.telefono
    } for c in clientes]
    
    return JsonResponse(data, safe=False)

# ==================== PDF ====================
def ver_pdf_guia(request, id):
    guia = get_object_or_404(Guia, id=id)
    pdf = generar_pdf_guia(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="guia_{guia.numero_guia}.pdf"'
    return response

def descargar_pdf_guia(request, id):
    guia = get_object_or_404(Guia, id=id)
    pdf = generar_pdf_guia(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="guia_{guia.numero_guia}.pdf"'
    return response


def ver_pdf_rollo(request, id):
    """Ver PDF en tamaño rollo"""
    guia = get_object_or_404(Guia, id=id)
    pdf = generar_pdf_rollo(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="rollo_{guia.numero_guia}.pdf"'
    return response

def descargar_pdf_rollo(request, id):
    """Descargar PDF en tamaño rollo"""
    guia = get_object_or_404(Guia, id=id)
    pdf = generar_pdf_rollo(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="rollo_{guia.numero_guia}.pdf"'
    return response