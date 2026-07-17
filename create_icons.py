from PIL import Image, ImageDraw, ImageFont
import os

# Crear carpeta si no existe
os.makedirs('static/images', exist_ok=True)

def create_icon(size, filename):
    img = Image.new('RGB', (size, size), color='#1a237e')
    draw = ImageDraw.Draw(img)
    
    # Texto simple
    try:
        font = ImageFont.truetype("arial.ttf", size//3)
    except:
        font = ImageFont.load_default()
    
    draw.text((size//3, size//3), "🚚", fill='white', size=size//2)
    
    img.save(f'static/images/{filename}')
    print(f'Creado: {filename}')

create_icon(192, 'icon-192x192.png')
create_icon(512, 'icon-512x512.png')
create_icon(160, 'icon-160x160.png')

print("¡Íconos creados correctamente!")