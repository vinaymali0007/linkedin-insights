import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
import schemas
import os

# --- CONFIG ---
# If you decide to add login later, put creds here. 
# Without login, this will likely fail on many pages.
LINKEDIN_EMAIL = None 
LINKEDIN_PASSWORD = None

def get_driver():
    options = Options()
    options.add_argument("--headless") # Headless is mandatory for Docker
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage") # Crucial for Docker memory limits
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...")

    # Check for Docker Environment Variable
    selenium_url = os.getenv("SELENIUM_URL") 
    
    if selenium_url:
        print(f"[*] Connecting to Remote Selenium Grid at {selenium_url}")
        # Use Remote WebDriver for Docker
        driver = webdriver.Remote(
            command_executor=selenium_url,
            options=options
        )
    else:
        # Local execution (Assignment demo on laptop)
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
    return driver
def scrape_linkedin_page(linkedin_id: str) -> schemas.PageCreate:
    driver = get_driver()
    url = f"https://www.linkedin.com/company/{linkedin_id}/"
    
    try:
        print(f"[*] Navigating to {url}")
        driver.get(url)
        
        # Explicit wait for the main layout or the auth wall
        # We wait for EITHER the organization title OR the login form
        try:
            WebDriverWait(driver, 10).until(
                lambda d: d.find_elements(By.TAG_NAME, "h1") or d.find_elements(By.CLASS_NAME, "auth-wall-form")
            )
        except Exception:
            raise Exception("Timeout: Page did not load or structure changed.")

        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # 1. Check for Login Wall / Auth Wall
        if "auth_wall" in driver.page_source or "Sign In" in driver.title:
            raise Exception("Scraping Failed: LinkedIn Auth Wall hit. Login required.")

        # 2. Extract Data (Strict Mode - No Defaults)
        try:
            h1 = soup.find("h1")
            if not h1:
                raise Exception("Could not find Page Name (h1 tag). Layout might have changed.")
            name = h1.get_text(strip=True)
            
            # Helper to safely get text
            def get_text_safe(selector, attrs):
                tag = soup.find(selector, attrs)
                return tag.get_text(strip=True) if tag else None

            # Try to find industry/followers in the subtitle section
            # Note: exact classes vary by region/user-agent
            industry = get_text_safe("div", {"class": "org-top-card-summary-info-list__info-item"})
            
            # Followers is tricky, usually inside a truncated list. 
            # We look for any text containing 'followers' in the top card
            followers_text = soup.find(lambda tag: tag.name == "div" and "followers" in tag.text.lower())
            followers_count = 0
            if followers_text:
                # Extract digits only: "12,345 followers" -> 12345
                digits = ''.join(filter(str.isdigit, followers_text.get_text()))
                if digits:
                    followers_count = int(digits)

        except Exception as e:
            raise Exception(f"Parsing Error: {str(e)}")

        # 3. Posts (Strict)
        # We try to scroll once to trigger lazy load
        driver.execute_script("window.scrollTo(0, 500);")
        time.sleep(2)
        soup = BeautifulSoup(driver.page_source, "html.parser") # Re-parse after scroll
        
        post_cards = soup.find_all("div", class_="feed-shared-update-v2")
        scraped_posts = []
        
        for card in post_cards[:5]:
            text_div = card.find("div", class_="feed-shared-update-v2__description-wrapper")
            content = text_div.get_text(strip=True) if text_div else None
            
            # If strictly no content (e.g. image only), skip or handle
            if content:
                # Likes
                likes_cnt = 0
                likes_span = card.find("span", class_="social-details-social-counts__reactions-count")
                if likes_span:
                    likes_cnt = int(''.join(filter(str.isdigit, likes_span.get_text())))
                
                scraped_posts.append(schemas.PostCreate(
                    content=content,
                    likes_count=likes_cnt,
                    comments=[] 
                ))

        # 4. Employees (Strict)
        # Without login, the "People" tab is inaccessible. 
        # We return an empty list because we truthfully cannot access it.
        # We do NOT invent employees.
        employees = []

        return schemas.PageCreate(
            name=name,
            linkedin_id=linkedin_id,
            description="Scraped from public view.",
            website=f"https://linkedin.com/company/{linkedin_id}", # Fallback as real site is hidden usually
            industry=industry if industry else "Unknown",
            followers_count=followers_count,
            head_count=0, # Hidden on public view
            posts=scraped_posts,
            employees=employees
        )

    except Exception as e:
        # Re-raise so the API handles it as a 500/400 error
        print(f"[!] Scraper Critical Fail: {e}")
        raise e
        
    finally:
        driver.quit()