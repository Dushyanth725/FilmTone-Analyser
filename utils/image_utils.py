"""Image processing utilities with fallback for environments without PIL"""
import os
import logging

# Flag to track if PIL is available
has_pil = False
try:
    from PIL import Image
    has_pil = True
except ImportError:
    logging.warning("PIL not available, image processing features will be limited")

def process_image(image_path, max_size=None):
    """Process image with fallback for environments without PIL"""
    if not has_pil:
        # Return original file path when PIL is not available
        return image_path
    
    try:
        with Image.open(image_path) as img:
            if max_size:
                img.thumbnail(max_size)
            # Process image as needed
            return image_path
    except Exception as e:
        logging.error(f"Error processing image: {e}")
        return image_path

def validate_image(image_path):
    """Validate image with fallback"""
    if not has_pil:
        # Basic validation without PIL
        return os.path.exists(image_path) and os.path.getsize(image_path) > 0
    
    try:
        with Image.open(image_path) as img:
            img.verify()
            return True
    except Exception:
        return False