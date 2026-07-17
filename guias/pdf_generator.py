import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from io import BytesIO
from django.http import HttpResponse
from datetime import datetime
from reportlab.platypus import Paragraph as _Paragraph

Paragraph = lambda texto, estilo: _Paragraph(str(texto).upper(), estilo)

def generar_pdf_guia(guia):
    """Genera un PDF formal de la guía de transporte"""
    
    buffer = BytesIO()
    
    # Márgenes más reducidos para aprovechar la hoja A4
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=1.5*cm,
        bottomMargin=1.5*cm,
        leftMargin=1.5*cm,
        rightMargin=1.5*cm
    )
    
    elementos = []
    
    # ===== ESTILOS =====
    styles = getSampleStyleSheet()
    estilo_normal = ParagraphStyle('Normal_Style', parent=styles['Normal'], fontName='Helvetica', fontSize=8, spaceAfter=2)
    estilo_negrita = ParagraphStyle('Bold_Style', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, spaceAfter=2)
    estilo_titulo_caja = ParagraphStyle('Box_Title', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, alignment=TA_CENTER, textColor=colors.black)
    estilo_numero_caja = ParagraphStyle('Box_Num', parent=styles['Normal'], fontName='Helvetica', fontSize=10, alignment=TA_CENTER)
    
    # ===== ENCABEZADO =====
    # Logo (opcional)
    logo_path = 'static/images/logo.png'
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=4*cm, height=2*cm)
    else:
        logo = Paragraph("<b>[ LOGO EMPRESA ]</b>", estilo_normal)

    # Datos de la empresa
    datos_empresa = Paragraph(
        "<b>TRANS. COLQUE MACHICADO S.R.L. </b><br/>"
        "SERVICIOS DE TRASNSPORTE A NIVEL NACIONAL<br/>"
        "Teléfono: 78834336 - 72327400", 
        estilo_normal
    )

    # Recuadro derecho
    datos_recuadro = [
        [Paragraph("NIT :305982020", estilo_titulo_caja)],
        [Paragraph("GUÍA DE TRANSPORTE", estilo_titulo_caja)],
        [Paragraph(f"N° {guia.numero_guia}", estilo_numero_caja)]
    ]
    tabla_recuadro = Table(datos_recuadro, colWidths=[6*cm])
    tabla_recuadro.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))

    # Ensamblar encabezado
    tabla_encabezado = Table([[logo, datos_empresa, tabla_recuadro]], colWidths=[5.5*cm, 7*cm, 6*cm])
    tabla_encabezado.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (2,0), (2,0), 'RIGHT'),
    ]))
    
    elementos.append(tabla_encabezado)
    elementos.append(Spacer(1, 0.3*cm))
    elementos.append(Table([['']], colWidths=[18*cm], style=[('LINEBELOW', (0,0), (-1,-1), 1, colors.black)]))
    elementos.append(Spacer(1, 0.5*cm))

    # ===== FECHA Y ESTADO =====
    fecha_emision = guia.fecha_emision.strftime('%d/%m/%Y')
    
    # Estado (anulado o activo)
   
    datos_fecha_estado = [
        [Paragraph(f"<b>Fecha Emisión:</b> {fecha_emision}", estilo_normal)],
        
    ]
    tabla_fecha_estado = Table(datos_fecha_estado, colWidths=[18*cm])
    tabla_fecha_estado.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    elementos.append(tabla_fecha_estado)
    elementos.append(Spacer(1, 0.3*cm))

    # ===== DATOS GENERALES =====
    datos_generales = [
        [Paragraph("<b>Cliente:</b>", estilo_negrita), Paragraph(guia.cliente.razon_social, estilo_normal),
         Paragraph("<b>NIT/CI:</b>", estilo_negrita), Paragraph(guia.cliente.nit, estilo_normal)],
        
        [Paragraph("<b>Teléfono:</b>", estilo_negrita), Paragraph(guia.cliente.telefono or "No registrado", estilo_normal),
         Paragraph("<b>Dirección:</b>", estilo_negrita), Paragraph(guia.cliente.direccion or "No registrada", estilo_normal)],
        
        [Paragraph("<b>Origen:</b>", estilo_negrita), Paragraph(guia.origen, estilo_normal),
         Paragraph("<b>Destino:</b>", estilo_negrita), Paragraph(guia.destino, estilo_normal)],
        
        [Paragraph("<b>Tipo de servicio:</b>", estilo_negrita), Paragraph(guia.tipo_servicio or "No especificado", estilo_normal), "", ""],
    ]

    tabla_datos = Table(datos_generales, colWidths=[2.5*cm, 6.5*cm, 2.5*cm, 6.5*cm])
    tabla_datos.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
    ]))
    elementos.append(tabla_datos)
    elementos.append(Spacer(1, 0.5*cm))

    # ===== DETALLE DE ÍTEMS =====
    elementos.append(Paragraph("<b>DETALLE DE ÍTEMS</b>", estilo_negrita))
    elementos.append(Spacer(1, 0.2*cm))

    # Cabecera
    datos_items = [
        ['#', 'Descripción', 'Cantidad', 'Tipo', 'Valor Unitario', 'Subtotal']
    ]
    
    # Llenado de ítems
    if guia.detalles_carga.exists():
        for idx, item in enumerate(guia.detalles_carga.all(), 1):
            tipo_calculo = item.get_tipo_calculo_display() if hasattr(item, 'get_tipo_calculo_display') else "Unitario"
            datos_items.append([
                Paragraph(str(idx), estilo_normal),
                Paragraph(item.descripcion, estilo_normal),
                Paragraph(str(item.cantidad), estilo_normal),
                Paragraph(tipo_calculo, estilo_normal),
                Paragraph(f"{item.valor_unitario:.2f}", estilo_normal),
                Paragraph(f"{item.subtotal:.2f}", estilo_normal)
            ])
    else:
        datos_items.append(["", "Sin ítems registrados", "", "", "", ""])

    tabla_items = Table(datos_items, colWidths=[0.8*cm, 6*cm, 2*cm, 2.5*cm, 2.7*cm, 2.5*cm])
    tabla_items.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 7),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('ALIGN', (1,0), (1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEABOVE', (0,0), (-1,0), 1, colors.black),
        ('LINEBELOW', (0,0), (-1,0), 1, colors.black),
        ('LINEBELOW', (0,-1), (-1,-1), 1, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
    ]))
    elementos.append(tabla_items)
    elementos.append(Spacer(1, 0.5*cm))

    # ===== TOTAL =====
    total = guia.calcular_total() if hasattr(guia, 'calcular_total') else 0
    
    datos_total = [
        ["", "", "", "", Paragraph("<b>TOTAL:</b>", estilo_negrita), Paragraph(f"<b>{total:.2f} Bs.</b>", 
                   ParagraphStyle('Total', parent=estilo_negrita, fontSize=10))]
    ]
    
    tabla_total = Table(datos_total, colWidths=[0.8*cm, 6*cm, 2*cm, 2.5*cm, 2.7*cm, 2.5*cm])
    tabla_total.setStyle(TableStyle([
        ('ALIGN', (4,0), (-1,0), 'RIGHT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LINEABOVE', (4,0), (-1,0), 1, colors.black),
    ]))
    elementos.append(tabla_total)
    elementos.append(Spacer(1, 0.3*cm))

    # ===== OBSERVACIONES =====
    if guia.observaciones:
        elementos.append(Paragraph("<b>Observaciones:</b>", estilo_negrita))
        elementos.append(Paragraph(guia.observaciones, estilo_normal))
        elementos.append(Spacer(1, 0.3*cm))

    # ===== ANULACIÓN =====
    if guia.anulado:
        elementos.append(Paragraph("<b>GUÍA ANULADA</b>", 
                         ParagraphStyle('Anulado', parent=estilo_negrita, fontSize=10, textColor=colors.HexColor('#f44336'))))
        elementos.append(Paragraph(f"<b>Fecha anulación:</b> {guia.fecha_anulacion.strftime('%d/%m/%Y %H:%M') if guia.fecha_anulacion else 'No registrada'}", estilo_normal))
        if guia.motivo_anulacion:
            elementos.append(Paragraph(f"<b>Motivo:</b> {guia.motivo_anulacion}", estilo_normal))
        elementos.append(Spacer(1, 0.3*cm))

    # ===== PIE DE PÁGINA =====
    elementos.append(Spacer(1, 1*cm))
    elementos.append(Table([['']], colWidths=[18*cm], style=[('LINEABOVE', (0,0), (-1,-1), 1, colors.black)]))
    elementos.append(Spacer(1, 0.2*cm))
    elementos.append(Paragraph(
        f"Documento generado el {datetime.now().strftime('%d/%m/%Y %H:%M')} - Sistema POS TCM",
        ParagraphStyle('Pie', parent=styles['Normal'], fontSize=7, alignment=TA_CENTER, textColor=colors.darkgrey)
    ))

    # Generar el PDF
    doc.build(elementos)
    
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf

# ===== VISTAS PARA PDF =====
def descargar_pdf_guia(request, guia_id):
    """Vista para descargar el PDF de una guía"""
    from .models import Guia
    from django.shortcuts import get_object_or_404
    
    guia = get_object_or_404(Guia, id=guia_id)
    pdf = generar_pdf_guia(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="guia_{guia.numero_guia}.pdf"'
    return response

def ver_pdf_guia(request, guia_id):
    """Vista para ver el PDF en el navegador"""
    from .models import Guia
    from django.shortcuts import get_object_or_404
    
    guia = get_object_or_404(Guia, id=guia_id)
    pdf = generar_pdf_guia(guia)
    
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="guia_{guia.numero_guia}.pdf"'
    return response





import os
from io import BytesIO
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT

def generar_pdf_rollo(guia):
    """Genera un PDF elegante en tamaño rollo (80mm) con logo y tabla de detalles"""
    
    buffer = BytesIO()
    
    # Ancho imprimible real considerando márgenes de 3mm
    ancho_rollo = 80 * mm
    ancho_util = 74 * mm 
    
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(ancho_rollo, 600 * mm),  # Alto suficiente para contenido variable
        topMargin=3 * mm,
        bottomMargin=5 * mm,
        leftMargin=3 * mm,
        rightMargin=3 * mm
    )
    
    elementos = []
    styles = getSampleStyleSheet()
    
    # ===== ESTILOS TIPOGRÁFICOS =====
    estilo_empresa = ParagraphStyle('Empresa', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=11, leading=13, alignment=TA_CENTER)
    estilo_doc_tipo = ParagraphStyle('DocTipo', parent=styles['Normal'], fontName='Helvetica', fontSize=8, leading=10, alignment=TA_CENTER)
    estilo_doc_num = ParagraphStyle('DocNum', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=12, alignment=TA_CENTER)
    
    estilo_normal = ParagraphStyle('NormalTick', parent=styles['Normal'], fontName='Helvetica', fontSize=7.5, leading=9.5)
    estilo_negrita = ParagraphStyle('BoldTick', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7.5, leading=9.5)
    
    # Estilos específicos para la tabla
    estilo_th = ParagraphStyle('TH', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=8, alignment=TA_CENTER)
    estilo_th_der = ParagraphStyle('TH_Der', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7, leading=8, alignment=TA_RIGHT)
    estilo_td_izq = ParagraphStyle('TD_Izq', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=8, alignment=TA_LEFT)
    estilo_td_cen = ParagraphStyle('TD_Cen', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=8, alignment=TA_CENTER)
    estilo_td_der = ParagraphStyle('TD_Der', parent=styles['Normal'], fontName='Helvetica', fontSize=7, leading=8, alignment=TA_RIGHT)
    
    
    
    # ===== 2. RECUADRO DE DOCUMENTO =====
    elementos.append(Spacer(1, 2*mm))
    elementos.append(Paragraph("TRANS. COLQUE MACHICADO S.R.L.", estilo_empresa))
    elementos.append(Spacer(1, 1.5*mm))
    hdr_data = [
        [Paragraph("GUÍA DE TRANSPORTE", estilo_doc_tipo)],
        [Paragraph(f"N° {getattr(guia, 'numero_guia', 'G-0000')}", estilo_doc_num)]
    ]
    hdr_table = Table(hdr_data, colWidths=[ancho_util])
    hdr_table.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.8, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    elementos.append(hdr_table)
    elementos.append(Spacer(1, 2.5*mm))
    
    # ===== 1. LOGO DE LA EMPRESA =====
    logo_path = 'static/images/logo.png'  # <-- CAMBIA ESTO por la ruta real de tu logo
    if os.path.exists(logo_path):
        # Ajusta el width y height según la proporción de tu logo
        logo = Image(logo_path, width=60*mm, height=20*mm)
        elementos.append(logo)
    else:
        # Placeholder si no hay logo
        elementos.append(Paragraph("<b>[ ESPACIO PARA LOGO ]</b>", ParagraphStyle('LogoPlace', parent=estilo_empresa, fontSize=9, textColor=colors.darkgrey)))
    
    
    
    # ===== 3. DATOS GENERALES (FECHA, CLIENTE, SERVICIO) =====
    try:
        fecha_str = guia.fecha_emision.strftime('%d/%m/%Y %H:%M')
    except AttributeError:
        fecha_str = datetime.now().strftime('%d/%m/%Y %H:%M')
        
    cliente = getattr(guia, 'cliente', None)
    razon_social = getattr(cliente, 'razon_social', 'Consumidor Final') if cliente else 'Consumidor Final'
    nit_ci = getattr(cliente, 'nit', '0') if cliente else '0'

    datos_bloque1 = [
        [Paragraph("<b>Fecha:</b>", estilo_normal), Paragraph(fecha_str, estilo_normal)],
        [Paragraph("<b>Cliente:</b>", estilo_normal), Paragraph(str(razon_social), estilo_normal)],
        [Paragraph("<b>NIT/CI:</b>", estilo_normal), Paragraph(str(nit_ci), estilo_normal)],
    ]
    
    tbl_b1 = Table(datos_bloque1, colWidths=[14*mm, 60*mm])
    tbl_b1.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 1),
        ('TOPPADDING', (0,0), (-1,-1), 1),
    ]))
    elementos.append(tbl_b1)
    elementos.append(Spacer(1, 2*mm))

    # ===== 4. RUTA (ORIGEN Y DESTINO) =====
    origen = str(getattr(guia, 'direccion_origen', getattr(guia, 'origen', 'No especificado'))).upper()
    destino = str(getattr(guia, 'direccion_destino', getattr(guia, 'destino', 'No especificado'))).upper()

    datos_ruta = [
        [Paragraph(f"<b> Origen:</b> {origen}", estilo_normal)],
        [Paragraph(f"<b> Destino:</b> {destino}", estilo_normal)]
    ]
    tbl_ruta = Table(datos_ruta, colWidths=[ancho_util])
    tbl_ruta.setStyle(TableStyle([
        ('BOX', (0,0), (-1,-1), 0.5, colors.black),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 4),
        ('RIGHTPADDING', (0,0), (-1,-1), 4),
    ]))
    elementos.append(tbl_ruta)
    elementos.append(Spacer(1, 3*mm))

    # ===== 5. DETALLE DE ÍTEMS EN TABLA ESTRICTA =====
    # Título de la sección
    elementos.append(Paragraph("<b>DETALLE DE CARGA</b>", ParagraphStyle('TitTabla', parent=estilo_negrita, alignment=TA_CENTER)))
    elementos.append(Spacer(1, 1*mm))
    
    # Cabecera de la tabla
    datos_tabla_items = [
        [Paragraph("<b>CANT</b>", estilo_th), 
         Paragraph("<b>DESCRIPCIÓN</b>", estilo_th), 
         Paragraph("<b>P.U.</b>", estilo_th_der), 
         Paragraph("<b>SUBT</b>", estilo_th_der)]
    ]

    detalles = getattr(guia, 'detalles_carga', None)
    
    if detalles and detalles.exists():
        for item in detalles.all():
            desc = getattr(item, 'descripcion', '-')
            cant = getattr(item, 'cantidad', 1)
            v_unit = getattr(item, 'valor_unitario', getattr(item, 'precio_unitario', 0.0)) or 0.0
            
            if hasattr(item, 'subtotal') and item.subtotal:
                subt = item.subtotal
            elif hasattr(item, 'valor') and item.valor:
                subt = item.valor
            else:
                subt = cant * v_unit

            # Añadir fila de datos
            datos_tabla_items.append([
                Paragraph(str(cant), estilo_td_cen),
                Paragraph(str(desc), estilo_td_izq),
                Paragraph(f"{v_unit:.2f}", estilo_td_der),
                Paragraph(f"{subt:.2f}", estilo_td_der)
            ])
    else:
        # Fila vacía si no hay items
        datos_tabla_items.append([Paragraph("-", estilo_td_cen), Paragraph("Sin ítems", estilo_td_izq), Paragraph("-", estilo_td_der), Paragraph("-", estilo_td_der)])

    # Construcción de la tabla de detalles con anchos milimétricos (Total = 74mm)
    # Columnas: Cantidad (9mm), Descripción (31mm), Precio U. (15mm), Subtotal (19mm)
    tbl_items = Table(datos_tabla_items, colWidths=[9*mm, 31*mm, 15*mm, 19*mm])
    tbl_items.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 1),
        ('RIGHTPADDING', (0,0), (-1,-1), 1),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        # Líneas de diseño para la tabla
        ('LINEABOVE', (0,0), (-1,0), 0.8, colors.black),
        ('LINEBELOW', (0,0), (-1,0), 0.8, colors.black),
        ('LINEBELOW', (0,-1), (-1,-1), 0.5, colors.black),
    ]))
    elementos.append(tbl_items)
    elementos.append(Spacer(1, 3*mm))

    # ===== 6. TOTAL =====
    if hasattr(guia, 'calcular_total'):
        total_val = guia.calcular_total()
    else:
        total_val = getattr(guia, 'total', 0.0) or 0.0

    total_data = [
        [Paragraph("TOTAL:", ParagraphStyle('TLab', parent=estilo_negrita, fontSize=10, alignment=TA_RIGHT)), 
         Paragraph(f"{total_val:.2f} Bs.", ParagraphStyle('TVal', parent=estilo_negrita, fontSize=11, alignment=TA_RIGHT))]
    ]
    tbl_total = Table(total_data, colWidths=[40*mm, 34*mm])
    tbl_total.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ]))
    elementos.append(tbl_total)
    elementos.append(Spacer(1, 3*mm))

    # ===== 7. OBSERVACIONES =====
    obs = getattr(guia, 'observaciones', None)
    if obs:
        elementos.append(Paragraph("<b>Observaciones:</b>", estilo_negrita))
        elementos.append(Paragraph(str(obs), estilo_normal))
        elementos.append(Spacer(1, 2*mm))

    # ===== 8. PIE DE PÁGINA Y CORTE =====
    elementos.append(Spacer(1, 3*mm))
    elementos.append(Paragraph(". . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .", ParagraphStyle('Cut', parent=styles['Normal'], fontName='Helvetica', fontSize=6, alignment=TA_CENTER)))

    # Generar y retornar el buffer
    doc.build(elementos)
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf