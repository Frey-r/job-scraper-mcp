import pytest
import aiosqlite
import os
from job_scraper_mcp.database import init_db, upsert_company, upsert_job, start_scrape_run, finish_scrape_run
from job_scraper_mcp.analysis import get_growing_companies

TEST_DB = "test_jobs.db"

@pytest.fixture(autouse=True)
async def db_setup():
    """Setup test database before each test and teardown after."""
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    await init_db(TEST_DB)
    yield
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)

@pytest.mark.asyncio
async def test_upsert_company():
    company_id1 = await upsert_company(TEST_DB, "Tech Corp")
    assert company_id1 > 0
    
    company_id2 = await upsert_company(TEST_DB, "tech corp ", "techcorp.com")
    assert company_id1 == company_id2 # Should be same company due to normalization

@pytest.mark.asyncio
async def test_upsert_job_and_growing_companies():
    job1 = {
        "title": "Vendedor",
        "company_name": "Sales Corp",
        "location": "Santiago",
        "url": "https://example.com/1",
        "source": "Test",
        "job_type": "ventas"
    }
    job2 = {
        "title": "Soporte",
        "company_name": "Sales Corp",
        "location": "Santiago",
        "url": "https://example.com/2",
        "source": "Test",
        "job_type": "soporte"
    }
    job3 = {
        "title": "Vendedor 2",
        "company_name": "Sales Corp",
        "location": "Santiago",
        "url": "https://example.com/3",
        "source": "Test",
        "job_type": "ventas"
    }
    
    await upsert_job(TEST_DB, job1)
    await upsert_job(TEST_DB, job2)
    await upsert_job(TEST_DB, job3)
    
    growing = await get_growing_companies(TEST_DB, min_vacancies=2, days=7)
    assert len(growing) == 1
    assert growing[0]["company_name"] == "Sales Corp"
    assert growing[0]["vacancy_count"] == 3

@pytest.mark.asyncio
async def test_scrape_run():
    run_id = await start_scrape_run(TEST_DB, "GetOnBoard")
    assert run_id > 0
    
    await finish_scrape_run(TEST_DB, run_id, 25, "COMPLETED")
    
    async with aiosqlite.connect(TEST_DB) as db:
        async with db.execute("SELECT status, jobs_found FROM scrape_runs WHERE id = ?", (run_id,)) as cursor:
            row = await cursor.fetchone()
            assert row[0] == "COMPLETED"
            assert row[1] == 25
