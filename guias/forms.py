from django import forms
from django.forms import inlineformset_factory
from .models import Guia, DetalleCarga, Cliente
from datetime import datetime

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nit', 'razon_social', 'direccion', 'telefono', 'email']
        widgets = {
            'direccion': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'razon_social': forms.TextInput(attrs={'class': 'form-control'}),
            'nit': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class GuiaForm(forms.ModelForm):
    numero_guia = forms.CharField(
        label='N° Guía',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'readonly': True})
    )
    
    class Meta:
        model = Guia
        fields = [
            'numero_guia', 'fecha_emision',
            'cliente',
            'origen', 'destino',
            'tipo_servicio',
            'observaciones'
        ]
        widgets = {
            'fecha_emision': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cliente': forms.Select(attrs={'class': 'form-control'}),
            'origen': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: La Paz'}),
            'destino': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Santa Cruz'}),
            'tipo_servicio': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: Mudanza, Traslado, etc.'}),
            'observaciones': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Observaciones adicionales'}),
        }
        labels = {
            'fecha_emision': 'Fecha de emisión',
            'cliente': 'Cliente',
            'origen': 'Origen',
            'destino': 'Destino',
            'tipo_servicio': 'Tipo de servicio',
            'observaciones': 'Observaciones',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.initial.get('fecha_emision'):
            self.initial['fecha_emision'] = datetime.now().date()
        self.fields['cliente'].queryset = Cliente.objects.filter(activo=True)

class DetalleCargaForm(forms.ModelForm):
    class Meta:
        model = DetalleCarga
        fields = ['descripcion', 'cantidad', 'tipo_calculo', 'valor_unitario']
        widgets = {
            'descripcion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Descripción del ítem'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'value': '1'}),
            'tipo_calculo': forms.Select(attrs={'class': 'form-control'}),
            'valor_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'placeholder': '0.00'}),
        }
        labels = {
            'descripcion': 'Descripción',
            'cantidad': 'Cantidad',
            'tipo_calculo': 'Calcular por',
            'valor_unitario': 'Valor unitario',
        }

DetalleCargaFormSet = inlineformset_factory(
    Guia,
    DetalleCarga,
    form=DetalleCargaForm,
    extra=3,
    max_num=20,
    can_delete=True,
)

class GuiaAnulacionForm(forms.Form):
    motivo = forms.CharField(
        label='Motivo de anulación',
        widget=forms.Textarea(attrs={
            'rows': 3, 
            'class': 'form-control',
            'placeholder': 'Ingrese el motivo de la anulación...'
        }),
        required=True
    )