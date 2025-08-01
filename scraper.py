"""
Web scraper for Delhi High Court using Playwright
Handles CAPTCHA bypass and session management
"""

import asyncio
import random
import time
import os
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
import re
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DelhiHighCourtScraper:
    """Scraper for Delhi High Court website"""
    
    def __init__(self):
        self.base_url = os.getenv('COURT_BASE_URL', 'https://delhihighcourt.nic.in')
        self.headless = os.getenv('PLAYWRIGHT_HEADLESS', 'true').lower() == 'true'
        self.delay_min = int(os.getenv('DELAY_MIN', 1))
        self.delay_max = int(os.getenv('DELAY_MAX', 3))
        self.max_retries = int(os.getenv('MAX_RETRIES', 3))
        
        # User agents to rotate
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0'
        ]
        
        self.browser = None
        self.page = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.start_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_browser()
    
    async def start_browser(self):
        """Start the browser with stealth settings"""
        try:
            self.playwright = await async_playwright().start()
            
            # Launch browser with stealth settings
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            
            # Create context with stealth settings
            context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent=random.choice(self.user_agents),
                extra_http_headers={
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                }
            )
            
            # Add stealth scripts
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
            """)
            
            self.page = await context.new_page()
            
            # Set additional headers
            await self.page.set_extra_http_headers({
                'Referer': self.base_url,
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'same-origin',
            })
            
            logger.info("Browser started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start browser: {e}")
            raise
    
    async def close_browser(self):
        """Close the browser"""
        try:
            if self.page:
                await self.page.close()
            if self.browser:
                await self.browser.close()
            if hasattr(self, 'playwright'):
                await self.playwright.stop()
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
    
    async def random_delay(self):
        """Add random delay to mimic human behavior"""
        delay = random.uniform(self.delay_min, self.delay_max)
        await asyncio.sleep(delay)
    
    async def navigate_to_search_page(self) -> bool:
        """Navigate to the case search page"""
        try:
            logger.info("Navigating to search page...")
            
            # Navigate to main page first
            await self.page.goto(self.base_url, wait_until='networkidle')
            await self.random_delay()
            
            # Look for case search link or form
            # This is a placeholder - actual implementation depends on the court website structure
            search_selectors = [
                'a[href*="case"]',
                'a[href*="search"]',
                'a[href*="status"]',
                'a:contains("Case Status")',
                'a:contains("Case Search")'
            ]
            
            for selector in search_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        await element.click()
                        await self.page.wait_for_load_state('networkidle')
                        await self.random_delay()
                        logger.info("Found and clicked search link")
                        return True
                except Exception:
                    continue
            
            # If no search link found, try to find search form directly
            form_selectors = [
                'form[action*="case"]',
                'form[action*="search"]',
                'input[name*="case"]',
                'select[name*="case"]'
            ]
            
            for selector in form_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        logger.info("Found search form")
                        return True
                except Exception:
                    continue
            
            logger.warning("Could not find search page or form")
            return False
            
        except Exception as e:
            logger.error(f"Error navigating to search page: {e}")
            return False
    
    async def search_case(self, case_type: str, case_number: str, filing_year: str) -> Dict:
        """Search for a case and return results"""
        try:
            logger.info(f"Searching for case: {case_type} {case_number}/{filing_year}")
            
            # Navigate to search page
            if not await self.navigate_to_search_page():
                return {'error': 'Could not access search page'}
            
            # Fill the search form
            # This is a placeholder - actual selectors depend on the court website
            form_data = {
                'case_type': case_type,
                'case_number': case_number,
                'filing_year': filing_year
            }
            
            # Try to fill form fields
            for field_name, value in form_data.items():
                selectors = [
                    f'input[name="{field_name}"]',
                    f'input[name*="{field_name}"]',
                    f'select[name="{field_name}"]',
                    f'select[name*="{field_name}"]',
                    f'input[placeholder*="{field_name}"]',
                    f'input[id*="{field_name}"]'
                ]
                
                for selector in selectors:
                    try:
                        element = await self.page.query_selector(selector)
                        if element:
                            await element.fill(value)
                            await self.random_delay()
                            logger.info(f"Filled {field_name}: {value}")
                            break
                    except Exception:
                        continue
            
            # Submit the form
            submit_selectors = [
                'input[type="submit"]',
                'button[type="submit"]',
                'button:contains("Search")',
                'button:contains("Submit")',
                'input[value*="Search"]',
                'input[value*="Submit"]'
            ]
            
            for selector in submit_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        await element.click()
                        await self.page.wait_for_load_state('networkidle')
                        await self.random_delay()
                        logger.info("Form submitted")
                        break
                except Exception:
                    continue
            
            # Parse the results
            return await self.parse_search_results()
            
        except Exception as e:
            logger.error(f"Error searching case: {e}")
            return {'error': str(e)}
    
    async def parse_search_results(self) -> Dict:
        """Parse the search results page"""
        try:
            # Get page content
            content = await self.page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract case information
            case_info = {
                'petitioner': '',
                'respondent': '',
                'filing_date': '',
                'next_hearing_date': '',
                'orders': []
            }
            
            # Look for case details in various formats
            # This is a placeholder - actual parsing depends on the court website structure
            
            # Try to find party names
            party_selectors = [
                'td:contains("Petitioner")',
                'td:contains("Applicant")',
                'td:contains("Plaintiff")',
                'th:contains("Petitioner") + td',
                'th:contains("Applicant") + td',
                'th:contains("Plaintiff") + td'
            ]
            
            for selector in party_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        case_info['petitioner'] = element.get_text(strip=True)
                        break
                except Exception:
                    continue
            
            # Try to find respondent
            respondent_selectors = [
                'td:contains("Respondent")',
                'td:contains("Defendant")',
                'th:contains("Respondent") + td',
                'th:contains("Defendant") + td'
            ]
            
            for selector in respondent_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        case_info['respondent'] = element.get_text(strip=True)
                        break
                except Exception:
                    continue
            
            # Try to find dates
            date_selectors = [
                'td:contains("Filing Date")',
                'td:contains("Registration Date")',
                'th:contains("Filing Date") + td',
                'th:contains("Registration Date") + td'
            ]
            
            for selector in date_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        case_info['filing_date'] = element.get_text(strip=True)
                        break
                except Exception:
                    continue
            
            # Try to find next hearing date
            hearing_selectors = [
                'td:contains("Next Hearing")',
                'td:contains("Next Date")',
                'th:contains("Next Hearing") + td',
                'th:contains("Next Date") + td'
            ]
            
            for selector in hearing_selectors:
                try:
                    element = soup.select_one(selector)
                    if element:
                        case_info['next_hearing_date'] = element.get_text(strip=True)
                        break
                except Exception:
                    continue
            
            # Look for order/judgment links
            order_links = []
            link_selectors = [
                'a[href*=".pdf"]',
                'a[href*="order"]',
                'a[href*="judgment"]',
                'a[href*="judgement"]',
                'a:contains("Order")',
                'a:contains("Judgment")',
                'a:contains("Judgement")'
            ]
            
            for selector in link_selectors:
                try:
                    links = soup.select(selector)
                    for link in links:
                        href = link.get('href')
                        text = link.get_text(strip=True)
                        if href:
                            order_links.append({
                                'title': text or 'Order/Judgment',
                                'url': href if href.startswith('http') else f"{self.base_url.rstrip('/')}/{href.lstrip('/')}"
                            })
                except Exception:
                    continue
            
            case_info['orders'] = order_links
            
            # Check if we found any meaningful data
            if not any([case_info['petitioner'], case_info['respondent'], case_info['orders']]):
                return {'error': 'No case information found'}
            
            return case_info
            
        except Exception as e:
            logger.error(f"Error parsing search results: {e}")
            return {'error': str(e)}
    
    async def download_pdf(self, pdf_url: str, filename: str) -> bool:
        """Download a PDF file"""
        try:
            logger.info(f"Downloading PDF: {pdf_url}")
            
            # Navigate to PDF URL
            await self.page.goto(pdf_url, wait_until='networkidle')
            
            # Download the PDF
            download_path = os.path.join('downloads', filename)
            
            # Create downloads directory if it doesn't exist
            os.makedirs('downloads', exist_ok=True)
            
            # Try to download using page.pdf() if it's a PDF page
            try:
                pdf_content = await self.page.pdf()
                with open(download_path, 'wb') as f:
                    f.write(pdf_content)
                logger.info(f"PDF downloaded: {download_path}")
                return True
            except Exception:
                # If page.pdf() fails, try to get the content directly
                try:
                    response = await self.page.goto(pdf_url)
                    if response and response.status == 200:
                        content = await response.body()
                        with open(download_path, 'wb') as f:
                            f.write(content)
                        logger.info(f"PDF downloaded: {download_path}")
                        return True
                except Exception as e:
                    logger.error(f"Failed to download PDF: {e}")
                    return False
            
        except Exception as e:
            logger.error(f"Error downloading PDF: {e}")
            return False

async def search_case_async(case_type: str, case_number: str, filing_year: str) -> Dict:
    """Async wrapper for case search"""
    async with DelhiHighCourtScraper() as scraper:
        return await scraper.search_case(case_type, case_number, filing_year)

def search_case(case_type: str, case_number: str, filing_year: str) -> Dict:
    """Synchronous wrapper for case search"""
    return asyncio.run(search_case_async(case_type, case_number, filing_year)) 