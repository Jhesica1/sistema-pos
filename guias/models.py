from django.db import models
from datetime import datetime

# ==================== CLIENTES ====================
class Cliente(models.Model):
    nit = models.CharField('NIT/CI', max_length=20, unique=True)
    razon_social = models.CharField('Razón Social', max_length=200)
    direccion = models.TextField('Dirección', blank=True)
    telefono = models.CharField('Teléfono', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    activo = models.BooleanField('Activo', default=True)
    created_at = models.DateTimeField('Fecha creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha actualización', auto_now=True)

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['razon_social']

    def __str__(self):
        return f"{self.razon_social} - {self.nit}"


# ==================== GUÍAS DE REMISIÓN (TRANSPORTE) ====================
class Guia(models.Model):
    # ====== DATOS DE LA GUÍA ======
    numero_guia = models.CharField('N° Guía', max_length=20, unique=True)
    fecha_emision = models.DateField('Fecha de emisión', default=datetime.now)
    
    # ====== CLIENTE ======
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, verbose_name='Cliente')
    
    # ====== ORIGEN Y DESTINO ======
    origen = models.CharField('Origen', max_length=100)
    destino = models.CharField('Destino', max_length=100)
    
    # ====== TIPO DE SERVICIO ======
    tipo_servicio = models.CharField('Tipo de servicio', max_length=100, blank=True)
    
    # ====== OBSERVACIONES ======
    observaciones = models.TextField('Observaciones', blank=True)
    
    # ====== ANULACIÓN ======
    anulado = models.BooleanField('Anulado', default=False)
    fecha_anulacion = models.DateTimeField('Fecha anulación', null=True, blank=True)
    motivo_anulacion = models.TextField('Motivo anulación', blank=True)
    
    # ====== FECHAS AUTOMÁTICAS ======
    created_at = models.DateTimeField('Fecha creación', auto_now_add=True)
    updated_at = models.DateTimeField('Fecha actualización', auto_now=True)
    
    class Meta:
        verbose_name = 'Guía de Transporte'
        verbose_name_plural = 'Guías de Transporte'
        ordering = ['-fecha_emision', '-numero_guia']
        
    def __str__(self):
        return f"Guía {self.numero_guia} - {self.cliente.razon_social}"
    
    def calcular_total(self):
        """Calcula el total sumando todos los subtotales de los items"""
        total = sum(item.subtotal for item in self.detalles_carga.all())
        return total
    
    def anular(self, motivo=''):
        self.anulado = True
        self.fecha_anulacion = datetime.now()
        self.motivo_anulacion = motivo
        self.save()
    
    def es_anulable(self):
        return not self.anulado


# ==================== DETALLE DE LA CARGA ====================
class DetalleCarga(models.Model):
    guia = models.ForeignKey(Guia, on_delete=models.CASCADE, related_name='detalles_carga', verbose_name='Guía')
    
    # Opciones de cálculo
    TIPO_CALCULO_KILO = 'kilo'
    TIPO_CALCULO_UNITARIO = 'unitario'
    
    TIPOS_CALCULO = [
        (TIPO_CALCULO_KILO, 'Por Kilo'),
        (TIPO_CALCULO_UNITARIO, 'Costo Unitario'),
    ]
    
    # Campos del ítem
    descripcion = models.CharField('Descripción', max_length=200)
    cantidad = models.DecimalField('Cantidad', max_digits=10, decimal_places=2, default=1)
    tipo_calculo = models.CharField('Tipo de cálculo', max_length=20, choices=TIPOS_CALCULO, default=TIPO_CALCULO_UNITARIO)
    valor_unitario = models.DecimalField('Valor unitario', max_digits=12, decimal_places=2, default=0)
    subtotal = models.DecimalField('Subtotal', max_digits=12, decimal_places=2, default=0)
    
    created_at = models.DateTimeField('Fecha creación', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Detalle de Carga'
        verbose_name_plural = 'Detalles de Carga'
        ordering = ['id']
        
    def __str__(self):
        return f"{self.descripcion} - {self.subtotal} Bs."
    
    def calcular_subtotal(self):
        """Calcula el subtotal según el tipo de cálculo"""
        self.subtotal = self.cantidad * self.valor_unitario
        return self.subtotal
    
    def save(self, *args, **kwargs):
        self.calcular_subtotal()
        super().save(*args, **kwargs)