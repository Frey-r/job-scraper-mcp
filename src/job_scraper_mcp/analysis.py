import aiosqlite
import datetime
from typing import List, Dict, Any
from job_scraper_mcp.config import DB_PATH

async def get_growing_companies(db_path: str = DB_PATH, min_vacancies: int = 3, days: int = 7) -> List[Dict[str, Any]]:
    """
    Returns companies that have posted at least `min_vacancies` within the last `days`.
    This indicates they are actively growing their sales/support teams.
    """
    cutoff_date = (datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=days)).isoformat()
    
    query = '''
        SELECT 
            c.name as company_name,
            c.domain,
            COUNT(j.id) as vacancy_count,
            MIN(j.scraped_at) as first_seen,
            MAX(j.scraped_at) as last_seen
        FROM companies c
        JOIN jobs j ON c.id = j.company_id
        WHERE j.scraped_at >= ?
        GROUP BY c.id
        HAVING vacancy_count >= ?
        ORDER BY vacancy_count DESC
    '''
    
    results = []
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, (cutoff_date, min_vacancies)) as cursor:
            async for row in cursor:
                results.append(dict(row))
                
    return results

async def get_company_jobs(company_name: str, db_path: str = DB_PATH) -> List[Dict[str, Any]]:
    """Get all jobs listed by a specific company."""
    query = '''
        SELECT j.title, j.location, j.url, j.source, j.job_type, j.scraped_at
        FROM jobs j
        JOIN companies c ON j.company_id = c.id
        WHERE c.name LIKE ?
        ORDER BY j.scraped_at DESC
    '''
    
    results = []
    async with aiosqlite.connect(db_path) as db:
        db.row_factory = aiosqlite.Row
        # Using % for loose matching
        async with db.execute(query, (f"%{company_name}%",)) as cursor:
            async for row in cursor:
                results.append(dict(row))
                
    return results
