import json
import csv
import requests
import os
import time

def get_unique_species(csv_path):
    species = set()
    try:
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get('Species')
                if name and name.strip():
                    species.add(name.strip())
    except Exception as e:
        print(f"Error reading CSV: {e}")
    return sorted(list(species))

def fetch_pokemon_data(pokemon_name):
    # Normalize name for PokeAPI (lowercase, hyphens instead of spaces)
    # Special cases for names that have spaces or punctuation
    api_name = pokemon_name.lower().replace(' ', '-').replace("'", "").replace(".", "")
    
    # Handle some specific PokeAPI naming conventions
    if api_name == "nidoran♀":
        api_name = "nidoran-f"
    elif api_name == "nidoran♂":
        api_name = "nidoran-m"
    elif "nidoran" in api_name:
        if "f" in api_name or "female" in api_name: api_name = "nidoran-f"
        elif "m" in api_name or "male" in api_name: api_name = "nidoran-m"

    url = f"https://pokeapi.co/api/v2/pokemon/{api_name}/"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            
            # For Gen 3, some Pokemon have different types than in current gens.
            # E.g., Clefairy is now Fairy, but was Normal in Gen 3.
            # PokeAPI 'past_types' handle this.
            
            types = [t['type']['name'] for t in data['types']]

            for past in data.get('past_types', []):
                vg_url = past['generation']['url'] # Using generation URL instead of version_group
                gen_id = int(vg_url.strip('/').split('/')[-1])
                
                # If the change happened in Gen 6 or later, then for Gen 3 we want the types that were active then.
                if gen_id > 3: 
                    # This change happened after Gen 3, so its types were different in Gen 3
                    types = [t['type']['name'] for t in past['types']]
            
            # Simple check: If Fairy is there, it's NOT Gen 3.
            if 'fairy' in types:
                for past in data.get('past_types', []):
                    past_type_names = [t['type']['name'] for t in past['types']]
                    if 'fairy' not in past_type_names:
                        types = past_type_names
                        break
            
            pokemon_info = {
                'name': pokemon_name,
                'api_name': api_name,
                'types': types,
                'id': data['id']
            }

            if 'fairy' in types:
                print(f"Warning: {pokemon_name} still has Fairy type!")
                
            return pokemon_info
        else:
            print(f"Failed to fetch {pokemon_name} (Status: {response.status_code})")
            return None
    except Exception as e:
        print(f"Error fetching {pokemon_name}: {e}")
        return None

def main():
    csv_path = 'frontier_pokemon_clean.csv'
    output_path = 'pokemon_data.json'
    
    unique_species = get_unique_species(csv_path)
    print(f"Found {len(unique_species)} unique species.")
    
    pokemon_data_results = {}
    
    # Load existing data if possible to resume
    if os.path.exists(output_path):
        with open(output_path, 'r') as f:
            pokemon_data_results = json.load(f)
    
    for species in unique_species:
        if species in pokemon_data_results:
            continue
            
        print(f"Fetching {species}...")
        data = fetch_pokemon_data(species)
        if data:
            pokemon_data_results[species] = data
        
        # Sleep to be polite to PokeAPI
        time.sleep(0.1)
        
        # Save progress every 10 species
        if len(pokemon_data_results) % 10 == 0:
            with open(output_path, 'w') as f:
                json.dump(pokemon_data_results, f, indent=4)

    with open(output_path, 'w') as f:
        json.dump(pokemon_data_results, f, indent=4)
    
    print(f"Done! Saved data for {len(pokemon_data_results)} species to {output_path}")

if __name__ == "__main__":
    main()
