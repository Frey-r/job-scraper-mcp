import re
import urllib.parse
from typing import List, Dict, Any
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

from job_scraper_mcp.scrapers.base import BaseScraper
from job_scraper_mcp.config import COUNTRIES

class ComputrabajoScraper(BaseScraper):
    def __init__(self, page: Page):
        super().__init__(page, "Computrabajo")
        self.country_code = COUNTRIES.get("computrabajo", "cl")
        self.base_url = f"https://{self.country_code}.computrabajo.com"

    async def scrape(self, keywords: List[str], max_pages: int = 1) -> List[Dict[str, Any]]:
        all_jobs = []
        for keyword in keywords:
            encoded_keyword = urllib.parse.quote_plus(keyword)
            # URL shape for Computrabajo
            url = f"{self.base_url}/trabajo-de-{encoded_keyword}"
            print(f"[{self.source_name}] Navigating to: {url}")
            
            try:
                await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await self.random_delay()
                
                for page_num in range(1, max_pages + 1):
                    print(f"[{self.source_name}] Scraping page {page_num} for '{keyword}'")
                    await self.mock_human_behavior()
                    
                    # Wait for articles / job cards to load
                    try:
                        await self.page.wait_for_selector('article.box_offer', timeout=10000)
                    except PlaywrightTimeoutError:
                        print(f"[{self.source_name}] No more job cards found or timeout.")
                        break

                    # Locate all articles
                    articles = await self.page.locator('article.box_offer').all()
                    
                    for article in articles:
                        try:
                            title_locator = article.locator('h1.fs18.fwB > a')
                            title = await title_locator.inner_text()
                            job_path = await title_locator.get_attribute('href')
                            job_url = f"{self.base_url}{job_path}" if job_path else None
                            
                            company_locator = article.locator('.fs16:not(h1)')
                            company_name_raw = await company_locator.first.inner_text()
                            # Clean up random newline, split usually formatted as "Company Name \n Location"
                            company_name = company_name_raw.split('\n')[0].strip() if company_name_raw else "Unknown Company"
                            
                            location = ""
                            spans = await article.locator('.fs16').all_inner_texts()
                            if len(spans) > 1:
                                location = spans[1].strip()

                            if job_url:
                                job_data = {
                                    "title": title.strip(),
                                    "company_name": company_name,
                                    "location": location,
                                    "url": job_url,
                                    "source": self.source_name,
                                    "job_type": keyword
                                }
                                all_jobs.append(job_data)
                        except Exception as e:
                            print(f"[{self.source_name}] Error parsing job card: {e}")
                            pass
                            
                    # Pagination logic
                    if page_num < max_pages:
                        next_button = self.page.locator('a[data-path="siguiente"]')
                        if await next_button.count() > 0:
                            await next_button.first.click()
                            await self.random_delay()
                        else:
                            print(f"[{self.source_name}] No 'next' button.")
                            break

            except Exception as e:
                print(f"[{self.source_name}] Error during scrape of {keyword}: {e}")
                
        return all_jobs
