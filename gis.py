from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import spacy
import time

# =====================
# CONFIGURATION
# =====================

# Sources to scrape (expanded for better coverage)
sources = {
    # Major News Sites
    "Standard": "https://www.standardmedia.co.ke/kenya",
    "Nation": "https://nation.africa/kenya", 
    "The Star": "https://www.the-star.co.ke/news/",
    "Citizen TV": "https://citizentv.co.ke/news/",
    "KBC": "https://www.kbc.co.ke/news/",
    
    # Government & Agencies
    "NEMA": "https://nema.go.ke/",
    "Ministry of Water": "https://www.water.go.ke/",
    "Ministry of Environment": "https://www.environment.go.ke/",
    "KWS": "https://www.kws.go.ke/",
    
    # International Development
    "UNEP": "https://www.unep.org/news-and-stories",
    "World Bank Kenya": "https://www.worldbank.org/en/country/kenya",
}

# Tender sources (separate handling)
tender_sources = {
    "TendersOnTime GIS": "https://www.tendersontime.com/kenya-tenders/gis-tenders/",
    "Kenya Tenders": "https://www.kenya-tenders.com/",
    "Public Procurement Portal": "https://www.tenders.go.ke/",
    "IFMIS Tenders": "https://supplier.treasury.go.ke/",
}

# Enhanced GIS-related keywords (more comprehensive)
keywords = [
    # Environmental
    "water", "flood", "drought", "rain", "climate", "weather", "erosion",
    "deforestation", "forest", "tree", "conservation", "wildlife", "biodiversity",
    "pollution", "waste", "garbage", "sewage", "contamination", "toxic",
    
    # Infrastructure & Development  
    "infrastructure", "roads", "highway", "bridge", "dam", "pipeline", "electricity",
    "housing", "settlement", "urban", "rural", "development", "construction",
    "transport", "traffic", "public transport", "matatu", "bus",
    
    # Land & Agriculture
    "land", "agriculture", "farming", "crop", "livestock", "pasture", "irrigation",
    "soil", "fertility", "harvest", "food security", "famine", "hunger",
    "mapping", "survey", "boundary", "title deed", "land grab", "eviction",
    
    # Health & Sanitation
    "health", "disease", "outbreak", "epidemic", "sanitation", "hygiene",
    "hospital", "clinic", "medical", "healthcare", "malaria", "cholera",
    
    # Disasters & Emergencies
    "disaster", "emergency", "crisis", "evacuation", "relief", "aid",
    "fire", "drought", "famine", "landslide", "earthquake", "flooding",
    
    # Tender-specific keywords
    "tender", "bid", "procurement", "rfp", "supply", "delivery", "installation",
    "consultancy", "service", "equipment", "software", "hardware", "training"
]

# Tender-specific keywords
tender_keywords = [
    "gis", "geographic", "mapping", "survey", "gps", "satellite", "remote sensing",
    "cartography", "topography", "cad", "spatial", "geospatial", "geodata",
    "aerial", "photogrammetry", "lidar", "orthophoto", "imagery", "geocoding",
    "geoprocessing", "geodatabase", "web gis", "mobile gis", "arcgis", "qgis"
]

# NLP for counties/org detection
nlp = spacy.load("en_core_web_sm")

# =====================
# SELENIUM SETUP
# =====================
options = Options()
# options.add_argument("--headless")  # Commented out to see browser
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")  # Set window size

driver = webdriver.Chrome(options=options)

results = []

# =====================
# SCRAPING LOOP
# =====================
for source_name, url in sources.items():
    print(f"\n🌍 Scraping {source_name}...")
    
    try:
        driver.get(url)
        time.sleep(3)

        # Better scrolling strategy
        for i in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            # Try to click "Load More" buttons if they exist
            try:
                load_more = driver.find_element("xpath", "//button[contains(text(), 'Load More') or contains(text(), 'Show More')]")
                load_more.click()
                time.sleep(2)
            except:
                pass

        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # Better link extraction - more lenient approach
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            title = a.get_text(strip=True)
            
            # Skip navigation, social media, and irrelevant links
            if any(skip in href.lower() for skip in ["facebook", "twitter", "instagram", "youtube", "login", "register", "advertisement", "javascript:", "mailto:"]):
                continue
                
            # More lenient article detection
            if len(title) > 10:  # Lowered from 15
                # Check if it looks like an article or has relevant content
                if (any(indicator in href.lower() for indicator in ["article", "news", "story", "post", "kenya"]) or
                    any(indicator in title.lower() for indicator in ["news", "report", "update", "alert", "kenya"]) or
                    any(kw in title.lower() for kw in keywords[:20])):  # Check first 20 keywords
                    links.append(a)

        print(f"🔗 Found {len(links)} relevant links on {source_name}")
        
        # Debug: Show first few links
        if len(links) > 0:
            print(f"📝 Sample links found:")
            for i, link in enumerate(links[:3]):
                print(f"  {i+1}. {link.get_text(strip=True)[:80]}...")
        
    except Exception as e:
        print(f"⚠️ Error accessing {source_name}: {e}")
        continue

    for a in links:
        title = a.get_text(strip=True)
        href = a["href"]

        # Skip bad/short titles (more lenient)
        if not title or len(title) < 10:
            continue

        # Fix relative links
        if href.startswith("/"):
            href = url.rstrip("/") + href

        # Enhanced keyword matching (title + content preview)
        title_lower = title.lower()
        # More lenient matching - check title OR first few words of content
        if any(kw in title_lower for kw in keywords) or any(kw in title_lower for kw in keywords[:30]):
            try:
                # Open the article page
                driver.get(href)
                time.sleep(2)

                article_soup = BeautifulSoup(driver.page_source, "html.parser")
                
                # Better content extraction
                paragraphs = []
                for p in article_soup.find_all(["p", "div", "article", "section"]):
                    text = p.get_text(" ", strip=True)
                    if len(text) > 20:  # Skip very short paragraphs
                        paragraphs.append(text)
                
                full_text = " ".join(paragraphs[:10])  # First 10 paragraphs
                
                if not full_text or len(full_text) < 50:
                    continue  # skip empty or very short pages

                # Enhanced entity recognition
                doc = nlp(title + " " + full_text[:1000])  # Limit for performance
                entities = []
                for ent in doc.ents:
                    if ent.label_ in ["ORG", "GPE", "LOC"] and len(ent.text) > 2:
                        entities.append(ent.text)
                
                # Convert set to list before slicing
                unique_entities = list(set(entities))
                entity = ", ".join(unique_entities[:3]) if unique_entities else "Unknown"
                
                # Calculate relevance score
                keyword_matches = sum(1 for kw in keywords if kw in (title + full_text).lower())
                relevance_score = min(keyword_matches, 10)  # Cap at 10
                
                # Only save if relevant enough (lowered threshold)
                if relevance_score >= 1:
                    results.append([entity, title, full_text[:500], source_name, href, relevance_score])
                    print(f"✅ Added (Score: {relevance_score}): {title[:60]}...")

            except Exception as e:
                print(f"⚠️ Could not fetch article {href}: {e}")

# =====================
# TENDER SCRAPING
# =====================
print(f"\n🏛️ Starting tender scraping...")

for tender_name, url in tender_sources.items():
    print(f"\n📋 Scraping {tender_name}...")
    
    try:
        driver.get(url)
        time.sleep(3)

        # Scroll to load content
        for i in range(2):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        
        # Look for tender-specific elements
        tender_elements = []
        
        # Common tender selectors
        selectors = [
            "div[class*='tender']", "div[class*='bid']", "div[class*='procurement']",
            "tr", "li", "div[class*='item']", "article", "div[class*='notice']"
        ]
        
        for selector in selectors:
            elements = soup.select(selector)
            tender_elements.extend(elements)

        print(f"🔍 Found {len(tender_elements)} potential tender elements")

        for element in tender_elements:
            text = element.get_text(strip=True)
            
            if len(text) < 20:
                continue
                
            # Check for tender keywords
            text_lower = text.lower()
            if any(kw in text_lower for kw in tender_keywords):
                # Extract tender details
                title = text[:200] if len(text) > 200 else text
                
                # Look for deadline/date patterns
                import re
                date_patterns = [
                    r'deadline[:\s]+(\d{1,2}[-\/]\d{1,2}[-\/]\d{2,4})',
                    r'due[:\s]+(\d{1,2}[-\/]\d{1,2}[-\/]\d{2,4})',
                    r'closing[:\s]+(\d{1,2}[-\/]\d{1,2}[-\/]\d{2,4})',
                    r'(\d{1,2}[-\/]\d{1,2}[-\/]\d{2,4})'
                ]
                
                deadline = "Not specified"
                for pattern in date_patterns:
                    match = re.search(pattern, text_lower)
                    if match:
                        deadline = match.group(1)
                        break
                
                # Calculate relevance score
                keyword_matches = sum(1 for kw in tender_keywords if kw in text_lower)
                relevance_score = min(keyword_matches, 10)
                
                if relevance_score >= 1:  # Lower threshold for tenders
                    results.append([
                        "Tender", 
                        title, 
                        f"Deadline: {deadline} | {text[:300]}", 
                        tender_name, 
                        url, 
                        relevance_score
                    ])
                    print(f"✅ Added tender (Score: {relevance_score}): {title[:60]}...")

    except Exception as e:
        print(f"⚠️ Error scraping {tender_name}: {e}")

driver.quit()

# =====================
# SAVE RESULTS
# =====================
df = pd.DataFrame(results, columns=["County/Organization", "Title", "Excerpt", "Source", "Link", "Relevance_Score"])

# Sort by relevance score (highest first)
df = df.sort_values("Relevance_Score", ascending=False)

# Save to CSV
df.to_csv("GIS_Enhanced_Articles6.csv", index=False, encoding="utf-8")

# Print summary
print(f"\n✅ Done! {len(df)} high-quality articles saved to GIS_Enhanced_Articles.csv")
print(f"📊 Top 5 most relevant articles:")
for i, row in df.head().iterrows():
    print(f"  {i+1}. Score {row['Relevance_Score']}: {row['Title'][:70]}...")
