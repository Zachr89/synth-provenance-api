from PIL import Image, ImageDraw, ImageFont
import httpx
import io
from app.schemas import WatermarkConfig

async def apply_watermark(image_url: str, config: WatermarkConfig) -> str:
    """
    Download image, apply watermark, and return new URL
    
    In production, you'd:
    1. Download the image
    2. Apply watermark
    3. Upload to cloud storage (S3, Cloudflare R2, etc.)
    4. Return the new URL
    
    For this prototype, we'll return a modified local path
    """
    
    if config.type == "none":
        return image_url
    
    # Download image
    async with httpx.AsyncClient() as client:
        response = await client.get(image_url)
        response.raise_for_status()
        image_data = response.content
    
    # Open with PIL
    image = Image.open(io.BytesIO(image_data))
    
    if config.type == "visible":
        image = apply_visible_watermark(image, config)
    elif config.type == "invisible":
        image = apply_invisible_watermark(image, config)
    
    # In production: upload to cloud storage and return URL
    # For now, save locally and return mock URL
    output_path = f"/tmp/watermarked_{hash(image_url)}.png"
    image.save(output_path)
    
    return f"https://example.com/watermarked/{hash(image_url)}.png"

def apply_visible_watermark(image: Image.Image, config: WatermarkConfig) -> Image.Image:
    """Apply visible text watermark"""
    draw = ImageDraw.Draw(image)
    
    # Try to load a font, fallback to default
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", config.font_size)
    except:
        font = ImageFont.load_default()
    
    # Calculate position
    text = config.text
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    positions = {
        "top-left": (10, 10),
        "top-right": (image.width - text_width - 10, 10),
        "bottom-left": (10, image.height - text_height - 10),
        "bottom-right": (image.width - text_width - 10, image.height - text_height - 10),
        "center": ((image.width - text_width) // 2, (image.height - text_height) // 2)
    }
    
    position = positions.get(config.position, positions["bottom-right"])
    
    # Draw watermark with semi-transparency
    watermark_color = (255, 255, 255, int(config.opacity * 255))
    
    # Create a separate image for the watermark
    watermark = Image.new('RGBA', image.size, (0, 0, 0, 0))
    watermark_draw = ImageDraw.Draw(watermark)
    watermark_draw.text(position, text, font=font, fill=watermark_color)
    
    # Convert original to RGBA and composite
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    image = Image.alpha_composite(image, watermark)
    
    return image

def apply_invisible_watermark(image: Image.Image, config: WatermarkConfig) -> Image.Image:
    """
    Apply invisible watermark using frequency domain techniques
    
    This is a simplified version. Production implementation would use:
    - DCT-based watermarking
    - Spread spectrum techniques
    - Robust to compression/scaling
    """
    # For this prototype, we'll just add metadata
    # In production, you'd implement proper steganography
    
    from PIL.PngImagePlugin import PngInfo
    
    metadata = PngInfo()
    metadata.add_text("watermark", config.payload or "")
    
    # Save with metadata (simplified)
    return image
