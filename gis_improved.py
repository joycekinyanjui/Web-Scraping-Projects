from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd
import spacy
import re
import time
import random
import logging
import requests
from urllib.parse import urljoin, urlparse

# =====================
# LOGGING CONFIG
# =====================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# =====================
# OAKAR SERVICES DICTIONARY
# =====================
oakar_services = {
    "GIS Training": [
        "GIS training", "ArcGIS training", "QGIS training", 
        "remote sensing training", "capacity building", "training"
    ],
    "Hexagon": [
        "Hexagon", "HxGN", "ERDAS", "Power Portfolio", "Hexagon Geospatial"
    ],
    "VertiGIS": [
        "VertiGIS", "Geocortex", "workflow designer", "web mapping"
    ],
    "Mobile & Web GIS Applications": [
        "mobile GIS", "web GIS", "GeoPortal", "map app", 
        "GIS dashboard", "field data collection", "ArcGIS Online"
    ],
    "General GIS & Remote Sensing": [
        "GIS", "remote sensing", "geospatial", "satellite imagery", 
        "spatial analysis", "cartography"
    ]
}

# Kenya Counties (all 47)
kenya_counties = [
    "Nairobi", "Nakuru", "Kisumu", "Mombasa", "Turkana", "Garissa", "Kiambu", 
    "Uasin Gishu", "Kericho", "Machakos", "Kakamega", "Bungoma", "Busia", 
    "Vihiga", "Siaya", "Kisii", "Nyamira", "Migori", "Homa Bay",
    "Nandi", "Trans Nzoia", "West Pokot", "Elgeyo Marakwet", "Baringo",
    "Laikipia", "Narok", "Kajiado", "Bomet", "Nyandarua",
    "Nyeri", "Kirinyaga", "Murang'a", "Tharaka Nithi", "Embu",
    "Meru", "Isiolo", "Marsabit", "Samburu", "Lamu", "Tana River", "Kilifi",
    "Kwale", "Taita Taveta", "Makueni", "Kitui"
]

# =====================
# SOURCES
# =====================
sources = {
    # Major News Sites
    "Standard": "https://www.standardmedia.co.ke/kenya",
    "Nation": "https://nation.africa/kenya",
    "The Star": "https://www.the-star.co.ke/news/",
    "Citizen TV": "https://citizentv.co.ke/news/",
    "KBC": "https://www.kbc.co.ke/news/",
    "Business Daily": "https://www.businessdailyafrica.com/",
    "Capital FM": "https://www.capitalfm.co.ke/news/",
    "People Daily": "https://www.pd.co.ke/news/",
    "Kenya News Agency": "https://www.kenyanews.go.ke/",
    "The EastAfrican": "https://www.theeastafrican.co.ke/",

    # Government & Agencies
    "NEMA": "https://nema.go.ke/",
    "Ministry of Water": "https://www.water.go.ke/",
    "Ministry of Environment": "https://www.environment.go.ke/",
    "KWS": "https://www.kws.go.ke/",
    "WRA": "https://wra.go.ke/",
    "NDMA": "https://www.ndma.go.ke/",
    "Kenya Met": "https://meteo.go.ke/",
    "KNBS": "https://www.knbs.or.ke/",
    "KeRRA": "https://kerra.go.ke/",
    "KURA": "https://kura.go.ke/",

    # International Development
    "UNEP": "https://www.unep.org/news-and-stories",
    "World Bank Kenya": "https://www.worldbank.org/en/country/kenya",
    "FAO Kenya": "https://www.fao.org/kenya/en/",
    "USAID Kenya": "https://www.usaid.gov/kenya",
    "UN-Habitat": "https://unhabitat.org/",
    "AfDB Kenya": "https://www.afdb.org/en/countries/east-africa/kenya",
}

tender_sources = {
    "TendersOnTime GIS": "https://www.tendersontime.com/kenya-tenders/gis-tenders/",
    "Kenya Tenders": "https://www.kenya-tenders.com/",
    "Public Procurement Portal": "https://www.tenders.go.ke/",
    "IFMIS Tenders": "https://supplier.treasury.go.ke/",
    "AfDB Procurement": "https://www.afdb.org/en/projects-and-operations/procurement",
    "UNGM": "https://www.ungm.org/",
    "DevelopmentAid": "https://www.developmentaid.org/",
    "DG Market": "https://www.dgmarket.com/tenders/africa/kenya",
}

# =====================
# KEYWORDS
# =====================
keywords = [
    "water","flood","drought","rain","climate","weather","erosion","deforestation",
    "forest","tree","conservation","wildlife","biodiversity","pollution","waste",
    "garbage","sewage","contamination","toxic","infrastructure","roads","highway",
    "bridge","dam","pipeline","electricity","housing","settlement","urban","rural",
    "development","construction","transport","traffic","land","agriculture","farming",
    "crop","livestock","pasture","irrigation","soil","fertility","harvest","food security",
    "famine","hunger","mapping","survey","boundary","title deed","health","sanitation",
    "hygiene","hospital","clinic","medical","disaster","emergency","relief","aid","fire",
    "landslide","earthquake","flooding","tender","bid","procurement","rfp","supply",
    "delivery","installation","consultancy","equipment","software","hardware","training"
]

tender_keywords = [
    "gis","geographic","mapping","survey","gps","satellite","remote sensing",
    "cartography","topography","cad","spatial","geospatial","geodata","aerial",
    "photogrammetry","lidar","orthophoto","imagery","geocoding","geoprocessing",
    "geodatabase","web gis","mobile gis","arcgis","qgis"
]

# =====================
# STEALTH CONFIGURATION
# =====================
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15"
]

# =====================
# HELPER FUNCTIONS
# =====================
def human_like_delay(min_seconds=1.2, max_seconds=3.7):
    """Human-like random delay"""
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)

def human_like_scroll(driver, scroll_pause_time=1.5):
    """Human-like gradual scrolling"""
    # Get scroll height
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    while True:
        # Scroll down gradually
        for i in range(3):
            driver.execute_script(f"window.scrollTo(0, {last_height * (i + 1) / 3});")
            human_like_delay(0.5, 1.2)
        
        # Wait to load page
        human_like_delay(scroll_pause_time, scroll_pause_time + 1)
        
        # Calculate new scroll height and compare with last scroll height
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

def simulate_human_behavior(driver):
    """Simulate human-like mouse movements and interactions"""
    try:
        # Random mouse movement
        action = ActionChains(driver)
        action.move_by_offset(random.randint(100, 500), random.randint(100, 300))
        action.perform()
        human_like_delay(0.5, 1.0)
        
        # Random scroll
        if random.random() < 0.3:  # 30% chance
            driver.execute_script(f"window.scrollBy(0, {random.randint(100, 300)});")
            human_like_delay(0.5, 1.0)
    except:
        pass

def validate_url(url):
    """Validate if URL looks legitimate"""
    try:
        # Skip empty or very short URLs
        if not url or len(url) < 5:
            return False
            
        # Skip fragment-only URLs (starting with #)
        if url.startswith('#'):
            return False
            
        # Skip common non-article patterns
        skip_patterns = [
            'javascript:', 'mailto:', 'tel:', '#', 
            '.pdf', '.jpg', '.png', '.gif', '.css', '.js',
            'login', 'register', 'subscribe', 'advertisement'
        ]
        
        url_lower = url.lower()
        for pattern in skip_patterns:
            if pattern in url_lower:
                return False
                
        # Must have proper structure
        parsed = urlparse(url)
        if not parsed.netloc and not parsed.path:
            return False
            
        # Check URL length
        if len(url) > 500 or len(url) < 10:
            return False
            
        return True
    except:
        return False

def validate_content(text, keywords):
    """Validate if content actually contains target keywords"""
    if not text or len(text) < 20:
        return False
        
    text_lower = text.lower()
    # Check if at least one keyword is present
    return any(kw in text_lower for kw in keywords)

def tag_oakar_services(text, service_dict=oakar_services):
    """Tag text with Oakar services that match"""
    tags = []
    lower_text = text.lower()
    for service, keywords in service_dict.items():
        if any(kw.lower() in lower_text for kw in keywords):
            tags.append(service)
    return tags

def extract_county(text):
    """Extract Kenya county from text"""
    for county in kenya_counties:
        if re.search(rf"\b{county}\b", text, re.IGNORECASE):
            return county
    return None

def smart_wait(driver, seconds=10):
    """Smart wait for page elements with human-like behavior"""
    try:
        WebDriverWait(driver, seconds).until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "a"))
        )
        # Simulate human behavior while waiting
        simulate_human_behavior(driver)
    except:
        logging.warning("Timeout waiting for page elements.")

def clean_text(text):
    """Clean and normalize text"""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"(advertisement|subscribe|login|register).*", "", text, flags=re.I)
    return text.strip()

def check_robots_txt(url):
    """Check robots.txt before scraping (basic implementation)"""
    try:
        domain = urlparse(url).netloc
        robots_url = f"https://{domain}/robots.txt"
        response = requests.get(robots_url, timeout=5)
        if response.status_code == 200:
            # Basic check - in production, use proper robots.txt parser
            if "disallow: /" in response.text.lower():
                logging.warning(f"Robots.txt may disallow scraping for {domain}")
                return False
    except:
        pass
    return True

# =====================
# SETUP
# =====================
nlp = spacy.load("en_core_web_sm")

def create_stealth_driver():
    """Create a stealth Chrome driver with human-like behavior"""
    options = Options()
    
    # Stealth options
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Random user agent
    user_agent = random.choice(USER_AGENTS)
    options.add_argument(f"--user-agent={user_agent}")
    
    # Window size (human-like)
    window_sizes = ["1920,1080", "1366,768", "1440,900", "1536,864"]
    options.add_argument(f"--window-size={random.choice(window_sizes)}")
    
    # Additional stealth options
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-images")  # Faster loading
    options.add_argument("--disable-javascript")  # Some sites block JS-heavy requests
    
    # Comment out headless to see browser
    # options.add_argument("--headless")
    
    driver = webdriver.Chrome(options=options)
    
    # Execute stealth script
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

driver = create_stealth_driver()

results = []

# =====================
# SCRAPING LOOP
# =====================
for source_name, url in sources.items():
    logging.info(f"🌍 Scraping {source_name}...")
    
    # Check robots.txt first
    if not check_robots_txt(url):
        logging.warning(f"⚠️ Skipping {source_name} due to robots.txt restrictions")
        continue
    
    try:
        # Human-like navigation
        driver.get(url)
        human_like_delay(2, 4)  # Initial page load wait
        
        # Simulate human behavior
        simulate_human_behavior(driver)
        
        # Smart wait for elements
        smart_wait(driver)
        
        # Human-like scrolling
        human_like_scroll(driver)
        
        # Additional human behavior
        simulate_human_behavior(driver)
        human_like_delay(1, 2)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        links = []

        for a in soup.find_all("a", href=True):
            title = a.get_text(strip=True)
            href = a["href"]
            
            # Basic validation
            if len(title) < 15: 
                continue
                
            # Skip navigation and non-content links
            if any(skip in title.lower() for skip in ["login", "register", "subscribe", "menu", "home", "about", "contact"]):
                continue
                
            # Validate URL
            if not validate_url(href):
                continue
                
            # Fix relative URLs
            if href.startswith("/"):
                href = urljoin(url, href)
            elif not href.startswith("http"):
                continue
                
            # Check if it looks like an article
            if not any(indicator in href.lower() for indicator in ["article", "news", "story", "post", "kenya", "africa"]):
                # Only include if title has keywords
                if not any(kw in title.lower() for kw in keywords[:20]):
                    continue
            
            # Final content validation
            if not validate_content(title, keywords):
                continue
            
            links.append((title, href))

        logging.info(f"🔗 Found {len(links)} relevant links on {source_name}")
        
        # Debug: Show sample links
        if len(links) > 0:
            logging.info(f"📝 Sample links found:")
            for i, (title, href) in enumerate(links[:3]):
                logging.info(f"  {i+1}. {title[:60]}... -> {href[:80]}...")

        # Limit links per site and add human-like selection
        selected_links = random.sample(links, min(len(links), 8)) if len(links) > 8 else links

        for i, (title, href) in enumerate(selected_links):
            try:
                # Human-like delay between requests
                if i > 0:
                    human_like_delay(1.5, 3.0)
                
                # Final URL validation before navigation
                if not href or href.startswith('#') or len(href) < 10:
                    logging.warning(f"⚠️ Skipping invalid URL: {href}")
                    continue
                
                # Navigate to article
                driver.get(href)
                human_like_delay(1, 2)
                
                # Simulate reading behavior
                simulate_human_behavior(driver)
                
                # Smart wait
                smart_wait(driver, 6)
                
                # Get article content
                soup_article = BeautifulSoup(driver.page_source, "html.parser")
                paragraphs = [p.get_text(" ", strip=True) for p in soup_article.find_all("p")]
                text = clean_text(" ".join(paragraphs[:8]))
                
                # Validate content quality
                if len(text) < 50 or not validate_content(text, keywords): 
                    continue

                # NLP entity extraction
                doc = nlp(title + " " + text[:500])
                entities = [ent.text for ent in doc.ents if ent.label_ in ["ORG","GPE","LOC"]]
                entities = list(set(entities))
                entity = ", ".join(entities[:3]) if entities else "Unknown"

                # Oakar service tagging
                services_matched = tag_oakar_services(title + " " + text)
                location = extract_county(title + " " + text)

                # relevance scoring
                kw_matches = sum(1 for kw in keywords if kw in (title + text).lower())
                score = min(kw_matches, 10)
                
                if score >= 1:
                    results.append([
                        entity, 
                        title, 
                        text[:500], 
                        source_name, 
                        href, 
                        score,
                        ", ".join(services_matched) if services_matched else "None",
                        location or "Unknown"
                    ])
                    logging.info(f"✅ Added: {title[:60]}... (Score {score}) | Services: {services_matched}")

            except Exception as e:
                logging.warning(f"⚠️ Article fetch error {href}: {e}")
                # Human-like delay after error
                human_like_delay(2, 4)

        # Longer delay between sources
        human_like_delay(3, 6)

    except Exception as e:
        logging.warning(f"⚠️ Error scraping {source_name}: {e}")
        # Longer delay after error
        human_like_delay(5, 8)

# =====================
# TENDER SCRAPING
# =====================
logging.info("🏛️ Starting tender scraping...")

for tender_name, url in tender_sources.items():
    logging.info(f"📋 Scraping {tender_name}...")
    
    # Check robots.txt first
    if not check_robots_txt(url):
        logging.warning(f"⚠️ Skipping {tender_name} due to robots.txt restrictions")
        continue
    
    try:
        # Human-like navigation
        driver.get(url)
        human_like_delay(2, 4)
        
        # Simulate human behavior
        simulate_human_behavior(driver)
        
        # Smart wait
        smart_wait(driver)
        
        # Human-like scrolling
        human_like_scroll(driver)
        
        # Additional human behavior
        simulate_human_behavior(driver)
        human_like_delay(1, 2)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # Look for tender-specific elements
        tender_elements = []
        selectors = [
            "div[class*='tender']", "div[class*='bid']", "div[class*='procurement']",
            "tr", "li", "div[class*='item']", "article", "div[class*='notice']"
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            tender_elements.extend(elements)

        logging.info(f"🔍 Found {len(tender_elements)} potential tender elements")

        for element in tender_elements:
            text = clean_text(element.get_text())
            if len(text) < 30:
                continue
                
            # Validate content
            if not validate_content(text, tender_keywords):
                continue
                
            text_lower = text.lower()
            
            # Extract deadline
            deadline = "Not specified"
            date_patterns = [
                r'deadline[:\s]+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
                r'due[:\s]+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
                r'closing[:\s]+(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})',
                r'(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})'
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, text_lower)
                if match:
                    deadline = match.group(1)
                    break

            # Oakar service tagging for tenders
            services_matched = tag_oakar_services(text)
            location = extract_county(text)

            score = min(sum(1 for kw in tender_keywords if kw in text_lower), 10)
            if score >= 1:
                title = text[:200]
                results.append([
                    "Tender", 
                    title, 
                    f"Deadline: {deadline} | {text[:300]}", 
                    tender_name, 
                    url, 
                    score,
                    ", ".join(services_matched) if services_matched else "None",
                    location or "Unknown"
                ])
                logging.info(f"✅ Added Tender: {title[:60]}... (Score {score}) | Services: {services_matched}")

        # Human-like delay between tender sources
        human_like_delay(3, 6)

    except Exception as e:
        logging.warning(f"⚠️ Error scraping {tender_name}: {e}")
        # Longer delay after error
        human_like_delay(5, 8)

driver.quit()

# =====================
# SAVE RESULTS
# =====================
df = pd.DataFrame(results, columns=[
    "Entity", "Title", "Excerpt", "Source", "Link", "Score", 
    "Oakar_Services", "Location"
])
df.drop_duplicates(subset=["Title","Link"], inplace=True)
df = df.sort_values("Score", ascending=False)
df.to_csv("Oakar_Opportunities.csv", index=False, encoding="utf-8")

logging.info(f"✅ Done! {len(df)} items saved to Oakar_Opportunities.csv")
logging.info(f"📊 Services found: {df['Oakar_Services'].value_counts().to_dict()}")
logging.info(f"📍 Locations found: {df['Location'].value_counts().to_dict()}")
