A pair of Python web-scraping projects for gathering GIS-related news/tenders and GIS/IT job listings across Kenyan and international sites.
Perfect as data pipelines for monitoring opportunities, building datasets for analysis, or feeding geospatial intelligence dashboards.

Contents

gis.py — Scrapes news, tenders and GIS-related articles from configured sources.
Output CSV columns: County/Organization, Title, Excerpt, Source, Link, Relevance_Score.
Default output file: GIS_Enhanced_Articles6.csv (script saves CSV and prints a summary).

jobs.py — Scrapes job boards and org pages for GIS/IT jobs.
Output CSV columns: Job Title, Source, Link.
Default output file: Kenya_Remote_GIS_IT_Jobs3.csv.

Requirements

Python 3.8+

Chrome browser (stable)

ChromeDriver matching installed Chrome version (or adjust to use a different WebDriver)

Recommended packages (these are used directly by the scripts):

selenium

beautifulsoup4

pandas

spacy

(optional) lxml

en_core_web_sm spaCy model (used in gis.py for entity recognition)

Quick setup

Create and activate virtual environment

python -m venv venv
source venv/bin/activate      # macOS / Linux
# or
venv\Scripts\activate         # Windows


Install dependencies

pip install selenium beautifulsoup4 pandas spacy lxml
python -m spacy download en_core_web_sm


ChromeDriver

Download ChromeDriver that matches your Chrome version from https://chromedriver.chromium.org/

Place the chromedriver binary on your PATH or next to the scripts, or set webdriver.Chrome(executable_path='/path/to/chromedriver') in the scripts.

How to run

From the project directory with the virtualenv activated:

python gis.py
# Wait until it finishes; output file: GIS_Enhanced_Articles6.csv

python jobs.py
# Output file: Kenya_Remote_GIS_IT_Jobs3.csv


Notes:

gis.py uses a non-headless browser by default (to see what it does). If you want it to run headless, toggle the options.add_argument("--headless") line in the script.

jobs.py configures options.add_argument("--headless=new") by default; change as needed.

Configuration & Customization
Sources

Each script contains a sources / job_sources dictionary near the top. To add/remove sources:

Edit the dictionary and add the site name → URL mapping.

For sites with relative links, the script attempts to resolve them but you may need to normalize URLs.

Keywords & Filtering

gis.py and jobs.py use lists of keywords to detect relevance. Edit the keywords or tender_keywords arrays to tune sensitivity for your domain (e.g., add public health, logistics, drone).

gis.py computes a Relevance_Score based on keyword matches; you can change the scoring logic or threshold.

Output

CSV filenames are set near the bottom of each script; change the to_csv(...) argument if you prefer a different name or location.

The scripts generate partial excerpts for human review; modify how full_text is assembled for longer or shorter excerpts.
