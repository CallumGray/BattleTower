import requests
from bs4 import BeautifulSoup
import os

def fetch_pokemon_images():
    url = "https://pokemondb.net/pokedex/national"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    print(f"Fetching page: {url}")
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch page. Status code: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    
    # PokemonDB structures the national pokedex by generations using <h2> headers
    # Generations 1, 2, and 3 are usually the first three.
    # We can find them by looking for the <h2> tags containing "Generation"
    
    generations = soup.find_all('h2')
    target_gens = []
    for gen in generations:
        text = gen.get_text()
        if "Generation 1" in text or "Generation 2" in text or "Generation 3" in text:
            # The pokemon cards are in the next div with class 'infocard-list'
            infocard_list = gen.find_next_sibling('div', class_='infocard-list')
            if infocard_list:
                target_gens.append(infocard_list)
    
    if not target_gens:
        print("Could not find Generations 1, 2, or 3 on the page.")
        return

    print(f"Found {len(target_gens)} generation sections. Starting download...")

    for infocard_list in target_gens:
        infocards = infocard_list.find_all('div', class_='infocard')
        for card in infocards:
            # Find the image and the name
            img_tag = card.find('img')
            name_tag = card.find('a', class_='ent-name')
            
            if img_tag and name_tag:
                # PokemonDB uses lazy loading for images. 
                # The actual source might be in 'data-src' or 'src'
                img_url = img_tag.get('data-src') or img_tag.get('src')
                pokemon_name = name_tag.get_text()
                
                # Sanitise name for filename (though Pokemon names are usually safe)
                filename = f"{pokemon_name}.jpg"
                
                if img_url:
                    try:
                        img_data = requests.get(img_url, headers=headers).content
                        with open(filename, 'wb') as f:
                            f.write(img_data)
                        print(f"Saved {filename}")
                    except Exception as e:
                        print(f"Error saving {pokemon_name}: {e}")

if __name__ == "__main__":
    fetch_pokemon_images()
