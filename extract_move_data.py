import json
import csv
import requests
import os
import time

def get_unique_moves(csv_path):
    moves = set()
    try:
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                for i in range(1, 5):
                    move_name = row.get(f'Move {i}')
                    if move_name and move_name.strip():
                        moves.add(move_name.strip())
    except Exception as e:
        print(f"Error reading CSV: {e}")
    return sorted(list(moves))

def fetch_move_data(move_name):
    # Normalize name for PokeAPI (lowercase, hyphens instead of spaces)
    # Handle CamelCase by inserting hyphens before capital letters (except the first one)

    import re
    normalized = re.sub(r'([a-z0-9])([A-Z])', r'\1-\2', move_name)
    api_name = normalized.lower().replace(' ', '-').replace("'", "")
    
    # Special cases for PokeAPI names
    if api_name == "faint-attack":
        api_name = "feint-attack"
    elif api_name == "hi-jump-kick":
        api_name = "high-jump-kick"
    elif api_name == "selfdestruct":
        api_name = "self-destruct"
    elif api_name == "smelling-salt":
        api_name = "smelling-salts"
    elif api_name == "softboiled":
        api_name = "soft-boiled"
    elif api_name == "vice-grip":
        api_name = "vise-grip"
    
    url = f"https://pokeapi.co/api/v2/move/{api_name}/"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            
            # Extract basic data
            move_info = {
                'name': move_name,
                'api_name': api_name,
                'type': data['type']['name'],
                'accuracy': data['accuracy'],
                'pp': data['pp'],
                'priority': data['priority'],
                'power': data['power'],
                'damage_class': data['damage_class']['name'],
                'gen3_power': data['power'], # Default to current power
                'gen3_accuracy': data['accuracy'],
                'gen3_pp': data['pp'],
                'gen3_type': data['type']['name']
            }
            
            # Check past values for Gen 3 (id: 3)
            # Past values are in 'past_values' array
            for past in data.get('past_values', []):

                change_gen = int(past['version_group']['url'].split('/')[-2])

                # Version groups:
                # Ruby/Sapphire is 5. Emerald is 6. FireRed/LeafGreen is 7. Diamond/Pearl is 8.
                vg_url = past['version_group']['url']
                vg_id = int(vg_url.strip('/').split('/')[-1])
                
                if vg_id > 7: # Change happened after Gen 3
                    if 'power' in past and past['power'] is not None:
                        move_info['gen3_power'] = past['power']
                    if 'accuracy' in past and past['accuracy'] is not None:
                        move_info['gen3_accuracy'] = past['accuracy']
                    if 'pp' in past and past['pp'] is not None:
                        move_info['gen3_pp'] = past['pp']
                    if 'type' in past and past['type'] is not None:
                        move_info['gen3_type'] = past['type']['name']

            # Generation data
            intro_gen = int(data['generation']['url'].split('/')[-2])
            if intro_gen > 3:
                print(f"Warning: {move_name} introduced in Gen {intro_gen}")
                return None

            return move_info
        else:
            print(f"Failed to fetch {move_name} (Status: {response.status_code})")
            return None
    except Exception as e:
        print(f"Error fetching {move_name}: {e}")
        return None

def main():
    csv_path = 'frontier_pokemon_clean.csv'
    output_path = 'move_data.json'
    
    unique_moves = get_unique_moves(csv_path)
    print(f"Found {len(unique_moves)} unique moves.")
    
    move_data_results = {}
    
    # Load existing data if possible to resume
    if os.path.exists(output_path):
        with open(output_path, 'r') as f:
            move_data_results = json.load(f)
    
    for move in unique_moves:
        if move in move_data_results:
            continue
            
        print(f"Fetching {move}...")
        data = fetch_move_data(move)
        if data:
            move_data_results[move] = data
        
        # Sleep to be polite to PokeAPI
        time.sleep(0.1)
        
        # Save progress every 10 moves
        if len(move_data_results) % 10 == 0:
            with open(output_path, 'w') as f:
                json.dump(move_data_results, f, indent=4)

    with open(output_path, 'w') as f:
        json.dump(move_data_results, f, indent=4)
    
    print(f"Done! Saved data for {len(move_data_results)} moves to {output_path}")

if __name__ == "__main__":
    main()
