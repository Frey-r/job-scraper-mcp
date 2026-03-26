# Job Scraper MCP

Este proyecto es un servidor de **Model Context Protocol (MCP)** diseñado para automatizar la búsqueda de ofertas de empleo en portales como Indeed, Computrabajo y Get on Board. Su objetivo principal es identificar empresas con un alto volumen de contratación en áreas de ventas y soporte.

## 🚀 Características

- **Scrapers Integrados:**
  - **Indeed:** Búsqueda automatizada filtrando por palabras clave.
  - **Computrabajo:** Soporte para múltiples países (configurable).
  - **Get on Board:** Extracción de datos de ofertas tecnológicas y comerciales.
- **Herramientas MCP:**
  - `scrape_indeed`: Ejecuta el scraper de Indeed.
  - `scrape_computrabajo`: Ejecuta el scraper de Computrabajo.
  - `scrape_getonboard`: Ejecuta el scraper de Get on Board.
  - `report_growing_companies`: Genera reportes de empresas con múltiples vacantes recientes.
  - `list_company_vacancies`: Lista todas las vacantes guardadas para una empresa específica.
- **Base de Datos:** Almacenamiento local en SQLite para seguimiento histórico.
- **Configuración Flexible:** Ajuste de palabras clave, modo headless, y límites de escaneo en `config.py`.

## 🛠️ Requisitos

- **Python 3.12+**
- **[uv](https://github.com/astral-sh/uv)** (Administrador de paquetes recomendado)

## 📦 Instalación

1. **Clonar el repositorio:**
   ```bash
   git clone <url-del-repositorio>
   cd job-scraper-mcp
   ```

2. **Sincronizar dependencias:**
   ```bash
   uv sync
   ```

3. **Instalar navegadores de Playwright:**
   ```bash
   uv run playwright install chromium
   ```

## ⚙️ Configuración

Puedes personalizar el comportamiento en `src/job_scraper_mcp/config.py`:
- `SEARCH_KEYWORDS`: Lista de términos a buscar (ej. "ventas", "soporte").
- `MAX_PAGES_PER_SOURCE`: Cuántas páginas recorrer por portal.
- `COUNTRIES`: Diccionario para definir el país en portales como Computrabajo (ej. `"computrabajo": "cl"` para Chile).

## 🚀 Ejecución

### Desarrollo
Para probar el servidor directamente:
```bash
uv run job-scraper-mcp
```

### Uso en Claude Desktop
Para conectar este servidor a Claude, añade lo siguiente a tu archivo `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "job-scraper": {
      "command": "uv",
      "args": [
        "--directory",
        "C:\\Users\\eduar\\Workspace\\job-scraper-mcp",
        "run",
        "job-scraper-mcp"
      ]
    }
  }
}
```

## 📝 Notas
Este proyecto utiliza `playwright` con agentes de usuario personalizados y pausas aleatorias para minimizar la detección automatizada, pero se recomienda usarlo con moderación respetando los términos de servicio de los sitios web.
