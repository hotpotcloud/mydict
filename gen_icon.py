"""Generate placeholder icon for dict-app."""
from PIL import Image, ImageDraw, ImageFont
import os

# Create a simple icon with "D" letter
sizes = [32, 128, 256]
icons_dir = r'D:\Apps\dict-app\src-tauri\icons'
os.makedirs(icons_dir, exist_ok=True)

for size in sizes:
    img = Image.new('RGBA', (size, size), (66, 133, 244, 255))  # Blue background
    draw = ImageDraw.Draw(img)
    
    # Draw "D" in center
    try:
        font = ImageFont.truetype("arial.ttf", size * 0.6)
    except:
        font = ImageFont.load_default()
    
    text = "D"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - size * 0.05
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=font)
    
    # Save PNG
    img.save(os.path.join(icons_dir, f'{size}x{size}.png'))
    print(f'Created {size}x{size}.png')

# Create ICO with multiple sizes
imgs = []
for size in sizes:
    imgs.append(Image.open(os.path.join(icons_dir, f'{size}x{size}.png')))
imgs[0].save(os.path.join(icons_dir, 'icon.ico'), format='ICO', sizes=[(s, s) for s in sizes])
print('Created icon.ico')

# Also create app icon (512x512)
img512 = Image.new('RGBA', (512, 512), (66, 133, 244, 255))
draw = ImageDraw.Draw(img512)
try:
    font = ImageFont.truetype("arial.ttf", 300)
except:
    font = ImageFont.load_default()
bbox = draw.textbbox((0, 0), "D", font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
draw.text(((512-tw)//2, (512-th)//2 - 25), "D", fill=(255, 255, 255, 255), font=font)
img512.save(os.path.join(icons_dir, 'icon.png'))
print('Created icon.png (512x512)')

print('Done!')
