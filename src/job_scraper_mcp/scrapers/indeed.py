import urllib.parse
from typing import List, Dict, Any
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

from job_scraper_mcp.scrapers.base import BaseScraper
from job_scraper_mcp.config import COUNTRIES

class IndeedScraper(BaseScraper):
    def __init__(self, page: Page):
        super().__init__(page, "Indeed")
        self.country_code = COUNTRIES.get("computrabajo", "cl")
        self.base_url = f"https://{self.country_code}.indeed.com"

    async def scrape(self, keywords: List[str], max_pages: int = 1) -> List[Dict[str, Any]]:
        all_jobs = []
        for keyword in keywords:
            encoded_keyword = urllib.parse.quote_plus(keyword)
            url = f"{self.base_url}/jobs?q={encoded_keyword}"
            print(f"[{self.source_name}] Navigating to: {url}")
            
            try:
                # Indeed is very aggressive with anti-bot, stealth mode is critical
                await self.page.goto(url, wait_until="domcontentloaded", timeout=45000)
                await self.random_delay()
                
                for page_num in range(1, max_pages + 1):
                    print(f"[{self.source_name}] Scraping page {page_num} for '{keyword}'")
                    await self.mock_human_behavior()
                    
                    try:
                        # Find job cards. Indeed uses `.job_seen_beacon` or `#mosaic-provider-jobcards`
                        await self.page.wait_for_selector('.job_seen_beacon', timeout=10000)
                    except PlaywrightTimeoutError:
                        print(f"[{self.source_name}] Timeout waiting for Indeed job cards. Possible CAPTCHA.")
                        break
                        
                    cards = await self.page.locator('.job_seen_beacon').all()
                    
                    for card in cards:
                        try:
                            title_el = card.locator('h2.jobTitle span[title]')
                            if await title_el.count() == 0:
                                title_el = card.locator('h2.jobTitle span').first
                                
                            title = await title_el.inner_text()
                            
                            company_el = card.locator('[data-testid="company-name"]')
                            company = await company_el.inner_text() if await company_el.count() > 0 else "Unknown Company"
                            
                            location_el = card.locator('[data-testid="text-location"]')
                            location = await location_el.inner_text() if await location_el.count() > 0 else ""
                            
                            link_el = card.locator('h2.jobTitle a')
                            path = await link_el.get_attribute('href')
                            job_url = f"https://indeed.com{path}" if path else None
                            
                            if job_url:
                                all_jobs.append({
                                    "title": title.strip(),
                                    "company_name": company.strip(),
                                    "location": location.strip(),
                                    "url": job_url,
                                    "source": self.source_name,
                                    "job_type": keyword
                                })
                        except Exception as e:
                            print(f"[{self.source_name}] Error parsing job card: {e}")
                    
                    if page_num < max_pages:
                        next_button = self.page.locator('[data-testid="pagination-page-next"]')
                        if await next_button.count() > 0:
                            await next_button.first.click()
                            await self.random_delay()
                        else:
                            break

            except Exception as e:
                print(f"[{self.source_name}] Error during scrape of {keyword}: {e}")
                
        return all_jobs
