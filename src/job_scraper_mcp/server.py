import asyncio
from typing import List, Optional
from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright

from job_scraper_mcp.database import init_db, upsert_job, start_scrape_run, finish_scrape_run
from job_scraper_mcp.config import DB_PATH, SEARCH_KEYWORDS, MAX_PAGES_PER_SOURCE, HEADLESS_BROWSER
from job_scraper_mcp.scrapers import ComputrabajoScraper, GetOnBoardScraper, IndeedScraper
from job_scraper_mcp.analysis import get_growing_companies, get_company_jobs

mcp = FastMCP("Job Scraper MCP", dependencies=["playwright", "aiosqlite"])

async def _run_scraper(scraper_class, name: str, max_pages: int = MAX_PAGES_PER_SOURCE):
    run_id = await start_scrape_run(DB_PATH, name)
    jobs_inserted = 0
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=HEADLESS_BROWSER)
            context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
            page = await context.new_page()
            
            scraper = scraper_class(page)
            jobs = await scraper.scrape(SEARCH_KEYWORDS, max_pages=max_pages)
            
            for job in jobs:
                await upsert_job(DB_PATH, job)
                jobs_inserted += 1
                
            await browser.close()
            
        await finish_scrape_run(DB_PATH, run_id, jobs_inserted, "COMPLETED")
        return f"Scraped {name} successfully. Found {jobs_inserted} jobs."
    except Exception as e:
        await finish_scrape_run(DB_PATH, run_id, jobs_inserted, f"FAILED: {str(e)}")
        return f"Failed to scrape {name}: {str(e)}"

@mcp.tool()
async def scrape_computrabajo(max_pages: int = MAX_PAGES_PER_SOURCE) -> str:
    """Ejecuta el scraper para Computrabajo."""
    await init_db()
    return await _run_scraper(ComputrabajoScraper, "Computrabajo", max_pages)

@mcp.tool()
async def scrape_getonboard(max_pages: int = MAX_PAGES_PER_SOURCE) -> str:
    """Ejecuta el scraper para Get on Board."""
    await init_db()
    return await _run_scraper(GetOnBoardScraper, "GetOnBoard", max_pages)

@mcp.tool()
async def scrape_indeed(max_pages: int = MAX_PAGES_PER_SOURCE) -> str:
    """Ejecuta el scraper para Indeed."""
    await init_db()
    return await _run_scraper(IndeedScraper, "Indeed", max_pages)

@mcp.tool()
async def report_growing_companies(min_vacancies: int = 3, days: int = 7) -> str:
    """Obtiene un reporte consolidado de empresas que están creciendo (multitud de vacantes de ventas/soporte)."""
    await init_db()
    companies = await get_growing_companies(DB_PATH, min_vacancies, days)
    
    if not companies:
        return "No se encontraron empresas con ese nivel de contratacion en los ultimos dias."
        
    report = ["### Empresas en Crecimiento (Ventas y Soporte)\n"]
    for c in companies:
        report.append(f"- **{c['company_name']}**: {c['vacancy_count']} vacantes (desde {c['first_seen'][:10]})")
        
    return "\n".join(report)

@mcp.tool()
async def list_company_vacancies(company_name: str) -> str:
    """Obtiene los detalles especificos de todas las vacantes asociadas a una empresa."""
    await init_db()
    jobs = await get_company_jobs(company_name, DB_PATH)
    
    if not jobs:
        return f"No se encontraron vacantes para {company_name}."
        
    report = [f"### Vacantes para {company_name}\n"]
    for j in jobs:
        report.append(f"- [{j['title']}]({j['url']}) - {j['location']} ({j['source']})")
        
    return "\n".join(report)

def main():
    mcp.run()

if __name__ == "__main__":
    main()
