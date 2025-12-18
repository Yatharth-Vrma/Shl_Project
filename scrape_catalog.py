import requests
from bs4 import BeautifulSoup
import json
import time
import re
from urllib.parse import urlparse

SITEMAP_URL = "https://www.shl.com/product-catalog-sitemap.xml"
OUTPUT_FILE = "shl_project/data/assessments.json"

def get_product_urls():
    print("Fetching sitemap...")
    try:
        response = requests.get(SITEMAP_URL)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'xml')
        urls = [loc.text for loc in soup.find_all('loc')]
        print(f"Found {len(urls)} URLs in sitemap.")
        return urls
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return []

def scrape_product(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')

        # 1. Title
        title_tag = soup.find('h1')
        title = title_tag.get_text(strip=True) if title_tag else "Unknown"

        # 2. Categories / Test Types (To filter Pre-packaged)
        categories = []
        # Look for field-type divs
        type_fields = soup.find_all('div', class_='field-type')
        for field in type_fields:
            items = field.find_all(class_='shl-select-item')
            for item in items:
                categories.append(item.get_text(strip=True))
        
        # FILTER: Ignore Pre-packaged
        if any("Pre-packaged Job Solutions" in cat for cat in categories):
            return None # Skip this product

        # 3. Description
        description = ""
        # Try meta description first
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            description = meta_desc['content']
        else:
            # Fallback to main content
            # This is a heuristic; looking for the first paragraph in a content area
            # Adjust based on observation if needed
            content_div = soup.find(class_='content-container') # Example class
            if content_div:
                p = content_div.find('p')
                if p:
                    description = p.get_text(strip=True)

        if not description or description == "N/A":
             # Last ditch: text from the first paragraph after h1
             if title_tag:
                 next_p = title_tag.find_next('p')
                 if next_p:
                     description = next_p.get_text(strip=True)

        # 4. Duration
        duration = "N/A"
        # Search for "Duration" label
        # Based on previous analysis: Parent text contains "Duration", next sibling is value
        # Or it might be in a definition list
        # We saw: <div class="field-label">Duration</div> ... value text
        duration_label = soup.find(lambda tag: tag.name == 'div' and 'field-label' in tag.get('class', []) and 'Duration' in tag.get_text())
        if duration_label:
             # Value might be in the next sibling or parent structure
             # In sample: <div class="field-items"><div class="field-item">...value...</div></div>
             # Let's try to find the value in the next element
             value_container = duration_label.find_next(class_='field-items')
             if value_container:
                 duration = value_container.get_text(strip=True)
             else:
                 # fallback
                 duration = duration_label.find_next(text=True).strip()

        # 5. Remote Support (Bonus)
        remote = "Unknown"
        # Similar logic if needed

        return {
            "name": title,
            "url": url,
            "description": description,
            "duration": duration,
            "categories": categories
        }

    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

def main():
    urls = get_product_urls()
    data = []
    
    print("Starting scrape...")
    # Limit for testing? No, the user wants the full thing.
    # But for the CLI interaction speed, I should be careful. 
    # The requirement is ~377+ items.
    
    count = 0
    success_count = 0
    
    for url in urls:
        # Filter strictly for product-catalog/view
        if "/solutions/products/product-catalog/view/" not in url:
            continue
            
        count += 1
        print(f"[{count}/{len(urls)}] Scraping: {url}")
        
        product = scrape_product(url)
        if product:
            data.append(product)
            success_count += 1
            print(f"  -> Added: {product['name']}")
        else:
            print(f"  -> Skipped (Pre-packaged or Error)")
            
        # time.sleep(0.1) # Be nice to the server
        
    print(f"Scraping complete. Found {success_count} valid individual assessments.")
    
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(data, f, indent=2)
        
    print(f"Data saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
