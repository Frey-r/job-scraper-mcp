import urllib.parse
from typing import List, Dict, Any
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

from job_scraper_mcp.scrapers.base import BaseScraper

class GetOnBoardScraper(BaseScraper):
    def __init__(self, page: Page):
        super().__init__(page, "GetOnBoard")
        self.base_url = "https://www.getonbrd.com"

    async def scrape(self, keywords: List[str], max_pages: int = 1) -> List[Dict[str, Any]]:
        all_jobs = []
        for keyword in keywords:
            encoded_keyword = urllib.parse.quote_plus(keyword)
            # URL shape: https://www.getonbrd.com/jobs?q=vendedor
            url = f"{self.base_url}/jobs?q={encoded_keyword}"
            print(f"[{self.source_name}] Navigating to: {url}")
            
            try:
                await self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await self.random_delay()
                
                # Get on Board tends to have an infinite scroll mechanism or specific pagination
                for page_num in range(1, max_pages + 1):
                    await self.mock_human_behavior()
                    
                    try:
                        # Find job cards. Get on board uses `.gb-results-list > div` usually
                        await self.page.wait_for_selector('.gb-results-list .gb-results-list__item', timeout=10000)
                    except PlaywrightTimeoutError:
                        break
                        
                    cards = await self.page.locator('.gb-results-list .gb-results-list__item').all()
                    
                    for card in cards:
                        try:
                            title = await card.locator('.gb-results-list__title').inner_text()
                            path = await card.get_attribute('href')
                            job_url = f"{self.base_url}{path}" if path and str(path).startswith('/') else path
                            
                            company = await card.locator('.gb-results-list__company').inner_text()
                            location = ""
                            try:
                                location = await card.locator('.gb-results-list__location').inner_text()
                            except:
                                pass
                                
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
                            
                    # Get on board uses a 'load more' button or infinite scroll
                    # We will simulate scrolling to bottom and see if new elements load
                    await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await self.random_delay()

            except Exception as e:
                print(f"[{self.source_name}] Error during scrape of {keyword}: {e}")
                
        return all_jobs
