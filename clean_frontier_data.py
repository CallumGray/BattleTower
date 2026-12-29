import pandas as pd

def clean_pokemon_data():
    # 1. Load the CSV
    df = pd.read_csv('frontier_pokemon.csv')
    
    # 2. Drop the lv100 columns (using case-insensitive match or exact name)
    # The columns identified: 'Level 100 stats', 'Lv 100 speed'
    columns_to_drop = [col for col in df.columns if '100' in col.lower()]
    df = df.drop(columns=columns_to_drop)
    
    # 3. Split the 'Level 50 stats' column (HP/Atk/Def/SpA/SpD/Spe)
    # Example format: '140/76/80/162/115/200'
    stat_cols = ['HP', 'Atk', 'Def', 'SpA', 'SpD', 'Spe']
    df[stat_cols] = df['Level 50 stats'].str.split('/', expand=True)
    
    # 4. Split the 'EVs (HP/Atk/Def/SpA/SpD/Spe)' column
    # Example format: ' 0 / 0 / 0 /255/ 0 /255'
    ev_cols = ['EV_HP', 'EV_Atk', 'EV_Def', 'EV_SpA', 'EV_SpD', 'EV_Spe']
    df[ev_cols] = df['EVs (HP/Atk/Def/SpA/SpD/Spe)'].str.split('/', expand=True)
    
    # Clean whitespace from the new columns
    for col in stat_cols + ev_cols:
        df[col] = df[col].astype(str).str.strip()
        
    # Drop the original combined columns as requested
    df = df.drop(columns=['Level 50 stats', 'EVs (HP/Atk/Def/SpA/SpD/Spe)'])

    # 5. Export to new CSV
    df.to_csv('frontier_pokemon_clean.csv', index=False)
    print("Exported cleaned data to frontier_pokemon_clean.csv")

if __name__ == "__main__":
    clean_pokemon_data()
