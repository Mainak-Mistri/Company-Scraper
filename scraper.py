import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from datetime import datetime
from extractor import extract_company_info
# -------------------------------
# Configuration
# -------------------------------

# Maximum number of pages to crawl per website
MAX_PAGES = 12

# High-signal pages to prioritize while crawling

PRIORITY_PATHS = [
    "about", "company", "products", "solutions",
    "industries", "pricing", "careers", "jobs", "contact"
]


# -------------------------------
# Helper: Extract internal links
# -------------------------------

def get_links(base_url, soup):
    """
    Extract internal (relative) links from a page and
    convert them into absolute URLs.
    """
    links = set()
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith("/"):
            links.add(urljoin(base_url, href))
    return links

def crawl_site(url):
    """
    Crawls a limited set of important public pages from the website.
    Returns:
    - pages: {url: BeautifulSoup object}
    - visited: set of visited URLs
    - errors: list of crawl errors (if any)
    """
    visited = set()
    pages = {}
    errors = []

    try:
        # Fetch homepage
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        pages[url] = soup
        visited.add(url)

        # Collect and prioritize internal links
        links = get_links(url, soup)
        prioritized = [
            l for l in links
            if any(p in l.lower() for p in PRIORITY_PATHS)
        ]

        # Crawl prioritized pages (bounded by MAX_PAGES)
        for link in prioritized[:MAX_PAGES - 1]:
            try:
                r = requests.get(link, timeout=10)
                pages[link] = BeautifulSoup(r.text, "html.parser")
                visited.add(link)
            except Exception as e:
                errors.append(f"{link}: {str(e)}")

    except Exception as e:
        errors.append(str(e))

    return pages, visited, errors

# -------------------------------
# Orchestrator
# -------------------------------

def run_scraper(url):
    """
    Main scraper pipeline:
    - Crawl site
    - Extract structured company information
    - Attach metadata (timestamp, pages visited, errors)
    """
    pages, visited, errors = crawl_site(url)
    result = extract_company_info(url, pages)
    # Attach metadata for transparency and auditability
    result["metadata"]["timestamp"] = datetime.utcnow().isoformat()
    result["metadata"]["pages_visited"] = list(visited)
    result["metadata"]["errors"] = errors if errors else ["none"]
    return result


# -------------------------------
# CLI Entry Point
# -------------------------------

if __name__ == "__main__":
    import json, sys
    # Read input URL from command line
    output = run_scraper(sys.argv[1])
    # print(json.dumps(output, indent=2))
    # Ensure output directory exists    
    os.makedirs("sample_outputs", exist_ok=True)

    # Generate filename based on domain name
    domain = urlparse(sys.argv[1]).netloc.replace("www.", "")
    file_path = f"sample_outputs/{domain}.json"

    # Save structured output as JSON
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"Output saved to {file_path}")

