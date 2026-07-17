from PIL import Image, ImageDraw, ImageFont
import os

# Crear carpeta si no existe
os.makedirs('static/images', exist_ok=True)

def create_icon(size, filename, text="🚚"):
    """Crea un ícono simple con el texto especificado"""
    img = Image.new('RGB', (size, size), color='#1a237e')
    draw = ImageDraw.Draw(img)
    
    # Intentar usar una fuente más grande
    try:
        # Para Windows
        font = ImageFont.truetype("arial.ttf", size//3)
    except:
        try:
            # Alternativa
            font = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", size//3)
        except:
            # Fuente por defecto
            font = ImageFont.load_default()
    
    # Dibujar el texto en el centro
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    
    draw.text((x, y), text, fill='white', font=font)
    
    img.save(f'static/images/{filename}')
    print(f'✅ Creado: {filename} ({size}x{size})')

# Crear todos los íconos necesarios
create_icon(160, 'icon-160x160.png')
create_icon(192, 'icon-192x192.png')
create_icon(512, 'icon-512x512.png')

print("\n🎉 ¡Todos los íconos creados correctamente!")
print("📁 Ubicación: static/images/")