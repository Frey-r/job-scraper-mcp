import asyncio
import random
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from playwright.async_api import Page
from job_scraper_mcp.config import REQUEST_DELAY_SECONDS

logger = logging.getLogger(__name__)

class BaseScraper(ABC):
    """Clase base para todos los scrapers de ofertas de empleo."""
    
    def __init__(self, page: Page, source_name: str):
        self.page = page
        self.source_name = source_name
    
    async def random_delay(self):
        """Añade un retraso aleatorio para parecer más humano."""
        delay = random.uniform(*REQUEST_DELAY_SECONDS)
        await asyncio.sleep(delay)
        
    async def mock_human_behavior(self):
        """Simula comportamiento humano básico (scroll, pausas cortas)."""
        try:
            # Scroll down randomly
            scroll_y = random.randint(300, 800)
            await self.page.evaluate(f"window.scrollBy(0, {scroll_y})")
            await asyncio.sleep(random.uniform(0.5, 1.5))
            
            # Scroll up slightly
            scroll_y = random.randint(100, 300)
            await self.page.evaluate(f"window.scrollBy(0, -{scroll_y})")
        except Exception as e:
            logger.debug(f"Error mockeando comportamiento humano: {e}")

    @abstractmethod
    async def scrape(self, keywords: List[str], max_pages: int = 1) -> List[Dict[str, Any]]:
        """
        Método principal que debe implementar cada scraper específico.
        Debe retornar una lista de diccionarios con formato:
        {
            "title": "...",
            "company_name": "...",
            "location": "...",
            "url": "...",
            "source": self.source_name,
            "job_type": "..."
        }
        """
        pass
