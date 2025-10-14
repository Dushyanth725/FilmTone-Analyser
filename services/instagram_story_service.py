"""
Instagram Story Image Generation Service for ROLLIT
Creates story-ready images with movie posters and AI-powered overlay text
"""

import io
import os
import requests
from typing import TYPE_CHECKING, Dict, Optional, Tuple, Union
import logging
from utils.image_utils import process_image, has_pil

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from PIL import ImageDraw, ImageFilter, ImageFont

    from PIL import Image

ImageType = Union[None, 'Image.Image']

# Define a fallback for Image.Image type annotation
if Image is not None:
    ImageType = Image.Image
else:
    ImageType = None

class InstagramStoryService:
    def __init__(self):
        self.story_size = (1080, 1920)  # Instagram Story dimensions
        self.poster_size = (800, 1200)  # Poster size within story
        self.poster_position = (140, 360)  # Center poster position
        
        # Brand colors
        self.brand_yellow = "#FFD700"
        self.brand_black = "#000000"
        self.brand_white = "#FFFFFF"
        self.accent_color = "#FF6B35"
        
    def create_story_image(self, movie_data: Dict, ai_score: Optional[int] = None) -> io.BytesIO:
        """
        Create an Instagram Story image with movie poster and AI-powered overlay text
        """
        if not has_pil:
            logger.warning("PIL not available, skipping story image creation")
            return None

        try:
            # Create base canvas
            story_img = Image.new("RGB", self.story_size, self.brand_black)
            
            # Add gradient background
            story_img = self._add_gradient_background(story_img)
            
            # Get and process poster image
            poster_path = movie_data.get('poster_path')
            if poster_path:
                poster_path = process_image(poster_path, max_size=self.poster_size)
                if poster_path:
                    story_img.paste(poster_path, self.poster_position)
            
            # Add overlay text
            story_img = self._add_overlay_text(story_img, movie_data, ai_score)
            
            # Add ROLLIT branding
            story_img = self._add_branding(story_img)
            
            # Convert to bytes
            img_buffer = io.BytesIO()
            story_img.save(img_buffer, format='JPEG', quality=95)
            img_buffer.seek(0)
            
            return img_buffer
            
        except Exception as e:
            logger.error(f"Error creating story image: {e}")
            return None
    
    def _add_gradient_background(self, img: ImageType) -> ImageType:
        """Add a subtle gradient background"""
        try:
            # Create gradient from black to dark gray
            gradient = Image.new("RGB", self.story_size, self.brand_black)
            draw = ImageDraw.Draw(gradient)
            
            # Simple vertical gradient
            for y in range(self.story_size[1]):
                color_value = int(20 * (y / self.story_size[1]))
                color = (color_value, color_value, color_value)
                draw.line([(0, y), (self.story_size[0], y)], fill=color)
            
            return gradient
        except:
            return img
    
    def _get_and_process_poster(self, poster_path: str) -> Optional[Image.Image]:
        """Download and process movie poster"""
        if not poster_path:
            return None
            
        try:
            # Construct full poster URL
            if poster_path.startswith('http'):
                poster_url = poster_path
            else:
                poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            
            # Download poster
            response = requests.get(poster_url, timeout=10)
            response.raise_for_status()
            
            # Open and resize poster
            poster = Image.open(io.BytesIO(response.content))
            poster = poster.resize(self.poster_size, Image.Resampling.LANCZOS)
            
            # Add subtle shadow/glow effect
            poster = self._add_poster_effects(poster)
            
            return poster
            
        except Exception as e:
            logger.warning(f"Could not load poster: {str(e)}")
            return None
    
    def _add_poster_effects(self, poster: Image.Image) -> Image.Image:
        """Add visual effects to the poster"""
        try:
            # Create a slightly larger canvas for shadow
            shadow_size = (self.poster_size[0] + 20, self.poster_size[1] + 20)
            shadow_canvas = Image.new("RGBA", shadow_size, (0, 0, 0, 0))
            
            # Create shadow
            shadow = Image.new("RGBA", self.poster_size, (0, 0, 0, 100))
            shadow = shadow.filter(ImageFilter.GaussianBlur(radius=10))
            
            # Paste shadow offset
            shadow_canvas.paste(shadow, (15, 15))
            # Paste poster on top
            shadow_canvas.paste(poster, (10, 10))
            
            # Convert back to RGB
            final_poster = Image.new("RGB", self.poster_size, self.brand_black)
            final_poster.paste(shadow_canvas, (-10, -10))
            
            return final_poster
        except:
            return poster
    
    def _add_overlay_text(self, img: Image.Image, movie_data: Dict, ai_score: Optional[int]) -> Image.Image:
        """Add AI-powered overlay text"""
        draw = ImageDraw.Draw(img)
        
        try:
            # Load fonts (fallback to default if custom fonts not available)
            title_font = self._get_font(80, bold=True)
            subtitle_font = self._get_font(60)
            small_font = self._get_font(45)
            
            # Top section text - matching your guide requirements
            top_texts = [
                "Just watched this 👀",
                "🔥 Recommended by ROLLIT"
            ]
            
            # Movie title
            title = movie_data.get('title', 'Great Movie')
            if len(title) > 25:
                title = title[:22] + "..."
            
            # Bottom section text
            bottom_texts = []
            if ai_score:
                bottom_texts.append(f"🧠 AI Match: {ai_score}%")
            else:
                bottom_texts.append("💥 Must Watch!")
            
            # Rating info
            if movie_data.get('vote_average'):
                rating = float(movie_data['vote_average'])
                bottom_texts.append(f"⭐ TMDB: {rating:.1f}/10")
            
            # Add top text
            y_pos = 80
            for text in top_texts:
                self._draw_text_with_outline(draw, text, (540, y_pos), title_font, 
                                           self.brand_yellow, self.brand_black)
                y_pos += 100
            
            # Add movie title
            self._draw_text_with_outline(draw, title, (540, 280), subtitle_font, 
                                       self.brand_white, self.brand_black)
            
            # Add bottom text
            y_pos = 1650
            for text in bottom_texts:
                self._draw_text_with_outline(draw, text, (540, y_pos), small_font, 
                                           self.brand_yellow, self.brand_black)
                y_pos += 80
                
        except Exception as e:
            logger.error(f"Error adding overlay text: {str(e)}")
        
        return img
    
    def _add_branding(self, img: Image.Image) -> Image.Image:
        """Add ROLLIT branding to the story"""
        draw = ImageDraw.Draw(img)
        
        try:
            brand_font = self._get_font(40, bold=True)
            
            # Add ROLLIT logo/text at bottom
            brand_text = "ROLLIT"
            self._draw_text_with_outline(draw, brand_text, (540, 1820), brand_font, 
                                       self.accent_color, self.brand_black)
            
            # Add small tagline
            tagline_font = self._get_font(30)
            tagline = "Your AI Movie Companion"
            self._draw_text_with_outline(draw, tagline, (540, 1860), tagline_font, 
                                       self.brand_white, self.brand_black)
                                       
        except Exception as e:
            logger.error(f"Error adding branding: {str(e)}")
        
        return img
    
    def _get_font(self, size: int, bold: bool = False):
        """Get font with fallback to default"""
        try:
            # Try to load system fonts
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/System/Library/Fonts/Arial.ttf",
                "/Windows/Fonts/arial.ttf"
            ]
            
            for font_path in font_paths:
                if os.path.exists(font_path):
                    return ImageFont.truetype(font_path, size)
            
            # Fallback to default font
            return ImageFont.load_default()
            
        except:
            return ImageFont.load_default()
    
    def _draw_text_with_outline(self, draw, text: str, position: Tuple[int, int], 
                              font, fill_color: str, outline_color: str):
        """Draw text with outline for better visibility"""
        x, y = position
        
        # Center text horizontally
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        x = x - (text_width // 2)
        
        # Draw outline
        outline_width = 3
        for dx in range(-outline_width, outline_width + 1):
            for dy in range(-outline_width, outline_width + 1):
                if dx != 0 or dy != 0:
                    draw.text((x + dx, y + dy), text, font=font, fill=outline_color)
        
        # Draw main text
        draw.text((x, y), text, font=font, fill=fill_color)
    
    def _create_fallback_story(self, movie_data: Dict) -> io.BytesIO:
        """Create a simple fallback story image"""
        try:
            img = Image.new("RGB", self.story_size, self.brand_black)
            draw = ImageDraw.Draw(img)
            
            font = self._get_font(60)
            title = movie_data.get('title', 'Movie Recommendation')
            
            # Simple centered text
            self._draw_text_with_outline(draw, "🎬 ROLLIT Recommends", (540, 800), font, 
                                       self.brand_yellow, self.brand_black)
            self._draw_text_with_outline(draw, title, (540, 900), font, 
                                       self.brand_white, self.brand_black)
            self._draw_text_with_outline(draw, "💥 Must Watch!", (540, 1000), font, 
                                       self.brand_yellow, self.brand_black)
            
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='JPEG', quality=95)
            img_buffer.seek(0)
            
            return img_buffer
            
        except Exception as e:
            logger.error(f"Error creating fallback story: {str(e)}")
            # Return minimal image
            img = Image.new("RGB", self.story_size, self.brand_black)
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='JPEG', quality=95)
            img_buffer.seek(0)
            return img_buffer

# Create service instance
instagram_story_service = InstagramStoryService()