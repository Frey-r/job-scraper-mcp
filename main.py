import sys
import os

# Añadir el directorio src al path para que el paquete job_scraper_mcp sea encontrado
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from job_scraper_mcp.server import main

if __name__ == "__main__":
    main()
