from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time

# =====================
# CONFIG: JOB SOURCES
# =====================
job_sources = {
    # Government / local
    "MyGov Jobs": "https://www.mygov.go.ke/",
    "Kenya Space Agency": "https://www.ksa.go.ke/vacancies",

    # Media job boards
    "Nation Jobs": "https://jobs.nation.africa/",
    "Standard Jobs": "https://www.standardmedia.co.ke/jobs",
    "BrighterMonday": "https://www.brightermonday.co.ke/jobs",

    # NGO / INGO / UN
    "UN Jobs": "https://unjobs.org/duty_stations/kenya",
    "ReliefWeb": "https://reliefweb.int/jobs/kenya",
    "Devex": "https://www.devex.com/jobs/search/location/kenya",
    "ImpactPool": "https://www.impactpool.org/jobs?location=kenya",
    "NGOJobsAfrica": "https://www.ngojobsinafrica.com/country/kenya/",

    # International NGOs with GIS/data jobs
    "World Vision": "https://www.wvi.org/careers",
    "Rainforest Alliance": "https://www.rainforest-alliance.org/about/careers/",
    "ILRI Jobs": "https://ilri.simplicant.com/jobs/",
    "One Acre Fund": "https://oneacrefund.org/work-with-us/job-openings/",
    "Wildlife Works": "https://wildlifeworks.com/pages/careers",
    "ACTED/REACH": "https://www.acted.org/en/careers/working-with-acted/offer/"

    # Companies / GIS tech
    ,"Esri Careers": "https://www.esri.com/careers/",
    "Google Kenya": "https://careers.google.com/jobs/results/?location=Kenya",
    "Microsoft Kenya": "https://jobs.careers.microsoft.com/global/en/search?q=&lc=Kenya",
    "IBM Careers": "https://www.ibm.com/careers",
    "GeoJobs Network": "https://geojobs.biz/jobs/"
}

# =====================
# CONFIG: KEYWORDS
# =====================
keywords = [
    # Core GIS
    "gis", "geospatial", "remote sensing", "mapping", "cartography", "lidar",
    "geomatics", "spatial", "survey", "geoinformatics", "geoint",
    "location intelligence",

    # Titles & variations
    "geospatial data scientist", "gis developer", "gis analyst", "gis technician",
    "remote sensing analyst", "cartographer", "geospatial intelligence",
    "geospatial consultant", "lidar analyst", "geospatial architect",
    "geomatics software engineer", "survey technician", "survey officer",
    "transportation planner", "urban data analyst", "environmental scientist",
    "environmental analyst", "smart city technologist", "data engineer",
    "full-stack developer", "mobile geospatial developer", "field data collector",

    # NGO / development variations
    "advisor", "research officer", "project officer", "data officer",
    "it officer", "information systems", "systems developer",

    # General IT
    "software", "developer", "database", "systems", "cybersecurity",
    "cloud", "data analyst", "machine learning", "ai"
]

location_filter = ["kenya", "remote", "africa"]

# =====================
# SELENIUM SETUP
# =====================
options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--window-size=1920,1080")
driver = webdriver.Chrome(options=options)

results = []

# =====================
# SCRAPE EACH SOURCE
# =====================
for site, url in job_sources.items():
    print(f"\n🌍 Scraping {site}...")
    try:
        driver.get(url)
    except Exception as e:
        print(f"❌ Failed to load {site}: {e}")
        continue

    time.sleep(5)

    # Scroll for lazy-loaded pages
    for _ in range(2):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Collect links and nearby text
    links = soup.find_all("a", href=True)
    for a in links:
        title = a.get_text(" ", strip=True)
        href = a["href"]

        # Sometimes the link text is short ("View Job"),
        # so check the parent container too
        if len(title) < 6 and a.parent:
            title = a.parent.get_text(" ", strip=True)

        if not title or len(title) < 6:
            continue

        if href.startswith("/"):
            href = url.rstrip("/") + href

        text_to_search = (title + " " + href).lower()

        if any(kw in text_to_search for kw in keywords):
            if any(loc in text_to_search for loc in location_filter):
                results.append([title, site, href])
                print(f"✅ Job found: {title[:90]}")

driver.quit()

# =====================
# SAVE TO FILE
# =====================
df = pd.DataFrame(results, columns=["Job Title", "Source", "Link"])
df.drop_duplicates(inplace=True)
df.to_csv("GIS_IT_Jobs3.csv", index=False, encoding="utf-8")

print(f"\n✅ Done! {len(df)} jobs saved to GIS_IT_Jobs.csv")
