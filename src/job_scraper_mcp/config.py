import os
from typing import List, Dict

DB_PATH: str = os.getenv("JOB_SCRAPER_DB_PATH", "jobs.db")

# Palabras clave para identificar empleos de ventas y soporte
SEARCH_KEYWORDS: List[str] = [
    "vendedor",
    "ventas",
    "ejecutivo de ventas",
    "sales representative",
    "soporte",
    "agente de soporte",
    "atención al cliente",
    "customer support",
    "customer success"
]

# Límite de páginas a escrapear por defecto para no saturar las páginas
MAX_PAGES_PER_SOURCE: int = 3

# Rango de retraso entre peticiones (segundos) para Stealth Mode
REQUEST_DELAY_SECONDS: tuple[float, float] = (1.5, 4.0)

# Países específicos por portal
COUNTRIES: Dict[str, str] = {
    "computrabajo": "cl"  # cl para Chile, ar para Argentina, mx para México...
}

# Configuración de Playwright
HEADLESS_BROWSER: bool = True
