import aiosqlite
import datetime
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

DB_PATH = "jobs.db"

async def init_db(db_path: str = DB_PATH) -> None:
    """Initialize the SQLite schema."""
    async with aiosqlite.connect(db_path) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                normalized_name TEXT NOT NULL,
                domain TEXT,
                first_seen TIMESTAMP NOT NULL,
                last_seen TIMESTAMP NOT NULL
            )
        ''')
        
        await db.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER,
                title TEXT NOT NULL,
                location TEXT,
                url TEXT UNIQUE NOT NULL,
                source TEXT NOT NULL,
                job_type TEXT,
                scraped_at TIMESTAMP NOT NULL,
                FOREIGN KEY (company_id) REFERENCES companies(id)
            )
        ''')
        
        await db.execute('''
            CREATE TABLE IF NOT EXISTS scrape_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source TEXT NOT NULL,
                started_at TIMESTAMP NOT NULL,
                finished_at TIMESTAMP,
                jobs_found INTEGER DEFAULT 0,
                status TEXT NOT NULL
            )
        ''')
        
        await db.commit()

async def upsert_company(db_path: str, name: str, domain: Optional[str] = None) -> int:
    """Insert or update a company, returning its ID."""
    now = datetime.datetime.now(datetime.UTC).isoformat()
    normalized_name = name.lower().strip()
    
    async with aiosqlite.connect(db_path) as db:
        # Check if company exists
        async with db.execute("SELECT id FROM companies WHERE normalized_name = ?", (normalized_name,)) as cursor:
            row = await cursor.fetchone()
            
            if row:
                company_id = row[0]
                await db.execute(
                    "UPDATE companies SET last_seen = ?, domain = COALESCE(?, domain) WHERE id = ?",
                    (now, domain, company_id)
                )
            else:
                cursor = await db.execute(
                    "INSERT INTO companies (name, normalized_name, domain, first_seen, last_seen) VALUES (?, ?, ?, ?, ?)",
                    (name, normalized_name, domain, now, now)
                )
                company_id = cursor.lastrowid
                
        await db.commit()
        return company_id

async def upsert_job(db_path: str, job_data: Dict[str, Any]) -> None:
    """Insert or update a job posting."""
    company_name = job_data.get('company_name', 'Unknown')
    company_id = await upsert_company(db_path, company_name)
    
    now = datetime.datetime.now(datetime.UTC).isoformat()
    url = job_data['url']
    
    async with aiosqlite.connect(db_path) as db:
        await db.execute('''
            INSERT INTO jobs (company_id, title, location, url, source, job_type, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                title=excluded.title,
                location=excluded.location,
                scraped_at=excluded.scraped_at
        ''', (
            company_id,
            job_data['title'],
            job_data.get('location'),
            url,
            job_data['source'],
            job_data.get('job_type'),
            now
        ))
        await db.commit()

async def start_scrape_run(db_path: str, source: str) -> int:
    async with aiosqlite.connect(db_path) as db:
        now = datetime.datetime.now(datetime.UTC).isoformat()
        cursor = await db.execute(
            "INSERT INTO scrape_runs (source, started_at, status) VALUES (?, ?, ?)",
            (source, now, "RUNNING")
        )
        await db.commit()
        return cursor.lastrowid

async def finish_scrape_run(db_path: str, run_id: int, jobs_found: int, status: str = "COMPLETED") -> None:
    async with aiosqlite.connect(db_path) as db:
        now = datetime.datetime.now(datetime.UTC).isoformat()
        await db.execute(
            "UPDATE scrape_runs SET finished_at = ?, jobs_found = ?, status = ? WHERE id = ?",
            (now, jobs_found, status, run_id)
        )
        await db.commit()
