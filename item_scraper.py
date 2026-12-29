import requests
from bs4 import BeautifulSoup
import os
import pandas as pd

def fetch_item_images():
    # URL for items list
    url = "https://pokemondb.net/item/all"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    # Extract unique items from the CSV
    csv_path = "frontier_pokemon_clean.csv"
    if not os.path.exists(csv_path):
        print(f"CSV file not found: {csv_path}")
        return

    df = pd.read_csv(csv_path)
    # Using 'Item' column and dropping NA values. 
    # Normalizing names slightly (lowercase and strip) can help if there are inconsistencies.
    unique_items = set(df['Item'].dropna().unique())
    print(f"Unique items from CSV: {len(unique_items)}")

    # Create directory for images if it doesn't exist
    save_dir = "item_images"
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)
        print(f"Created directory: {save_dir}")

    print(f"Fetching page: {url}")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch page. Status code: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Items are in a table with class 'data-table' (as found in inspection)
    table = soup.find('table', class_='data-table')
    if not table:
        print("Could not find the items table on the page.")
        return

    rows = table.find('tbody').find_all('tr')
    print(f"Found {len(rows)} items in the table. Starting search for target items...")

    # Mapping for items that have different names on PokemonDB
    name_mapping = {
        "BrightPowder": "Bright Powder",
        "TwistedSpoon": "Twisted Spoon",
        "BlackGlasses": "Black Glasses",
        "NeverMeltIce": "Never-Melt Ice",
        "SilverPowder": "Silver Powder",
        "DeepSeaScale": "Deep Sea Scale"
    }

    download_count = 0
    for row in rows:
        name_tag = row.find('a', class_='ent-name')
        if name_tag:
            item_name = name_tag.get_text().strip()
            
            # Check if this item is in our unique items list or mapped list
            target_item = None
            if item_name in unique_items:
                target_item = item_name
            else:
                # Check mapping (reverse mapping: PokemonDB name -> CSV name)
                for csv_name, db_name in name_mapping.items():
                    if item_name == db_name and csv_name in unique_items:
                        target_item = csv_name
                        break
            
            if target_item:
                img_tag = row.find('img')
                if img_tag:
                    # Item images seem to use 'src' (lazy-loading might use 'data-src' too, so check both)
                    img_url = img_tag.get('src') or img_tag.get('data-src')
                    
                    if img_url:
                        # Sanitize filename
                        safe_name = target_item.replace("'", "").replace("-", "_").replace(" ", "_")
                        filename = os.path.join(save_dir, f"{safe_name}.png")
                        
                        try:
                            # Avoid re-downloading if already exists
                            if not os.path.exists(filename):
                                img_data = requests.get(img_url, headers=headers).content
                                with open(filename, 'wb') as f:
                                    f.write(img_data)
                                print(f"Saved {item_name} -> {filename}")
                                download_count += 1
                            else:
                                # Mark as downloaded even if it exists
                                print(f"Item {item_name} already exists.")
                                download_count += 1
                        except Exception as e:
                            print(f"Error saving {item_name}: {e}")

    print(f"Finished. Successfully processed {download_count} out of {len(unique_items)} required items.")
    
    # Calculate processed names for missing items check
    processed_items = []
    for row in rows:
        nt = row.find('a', class_='ent-name')
        if nt:
            nm = nt.get_text().strip()
            if nm in unique_items:
                processed_items.append(nm)
            else:
                for csv_name, db_name in name_mapping.items():
                    if nm == db_name:
                        processed_items.append(csv_name)
    
    missing = unique_items - set(processed_items)
    if missing:
        print(f"Warning: Could not find the following items on the website: {missing}")

if __name__ == "__main__":
    fetch_item_images()
