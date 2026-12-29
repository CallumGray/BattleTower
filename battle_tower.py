import sys
import os
import json
import string
import re
import pandas as pd
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QLineEdit, QLabel, 
                             QPushButton, QFrame, QScrollArea, QSizePolicy,
                             QDialog, QTableWidget, QTableWidgetItem, QHeaderView,
                             QComboBox, QCheckBox, QSpinBox)
from PySide6.QtGui import QPixmap, QFont, QColor
from PySide6.QtCore import Qt, QSize, Signal, QTimer


def load_move_data():
    try:
        with open('move_data.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading move_data.json: {e}")
        return {}

def load_pokemon_data():
    try:
        with open('pokemon_data.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading pokemon_data.json: {e}")
        return {}

def normalize_name(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())

def get_move_data_global(move_name):
    if move_name in MOVE_DATA:
        return MOVE_DATA[move_name]
    
    # Try case-insensitive lookup
    for key in MOVE_DATA:
        if key.lower() == move_name.lower():
            return MOVE_DATA[key]
    
    # Try normalized lookup
    norm_move = normalize_name(move_name)
    for key in MOVE_DATA:
        if normalize_name(key) == norm_move:
            return MOVE_DATA[key]
    return None

MOVE_DATA = load_move_data()
POKEMON_DATA = load_pokemon_data()

TYPE_EFFECTIVENESS = {
    'normal': {'rock': 0.5, 'ghost': 0, 'steel': 0.5},
    'fire': {'fire': 0.5, 'water': 0.5, 'grass': 2, 'ice': 2, 'bug': 2, 'rock': 0.5, 'dragon': 0.5, 'steel': 2},
    'water': {'fire': 2, 'water': 0.5, 'grass': 0.5, 'ground': 2, 'rock': 2, 'dragon': 0.5},
    'electric': {'water': 2, 'electric': 0.5, 'grass': 0.5, 'ground': 0, 'flying': 2, 'dragon': 0.5},
    'grass': {'fire': 0.5, 'water': 2, 'grass': 0.5, 'poison': 0.5, 'ground': 2, 'flying': 0.5, 'bug': 0.5, 'rock': 2, 'dragon': 0.5, 'steel': 0.5},
    'ice': {'fire': 0.5, 'water': 0.5, 'grass': 2, 'ice': 0.5, 'ground': 2, 'flying': 2, 'dragon': 2, 'steel': 0.5},
    'fighting': {'normal': 2, 'ice': 2, 'poison': 0.5, 'flying': 0.5, 'psychic': 0.5, 'bug': 0.5, 'rock': 2, 'ghost': 0, 'dark': 2, 'steel': 2},
    'poison': {'grass': 2, 'poison': 0.5, 'ground': 0.5, 'rock': 0.5, 'ghost': 0.5, 'steel': 0},
    'ground': {'fire': 2, 'electric': 2, 'grass': 0.5, 'poison': 2, 'flying': 0, 'bug': 0.5, 'rock': 2, 'steel': 2},
    'flying': {'electric': 0.5, 'grass': 2, 'fighting': 2, 'bug': 2, 'rock': 0.5, 'steel': 0.5},
    'psychic': {'fighting': 2, 'poison': 2, 'psychic': 0.5, 'dark': 0, 'steel': 0.5},
    'bug': {'fire': 0.5, 'grass': 2, 'fighting': 0.5, 'poison': 0.5, 'flying': 0.5, 'psychic': 2, 'ghost': 0.5, 'dark': 2, 'steel': 0.5},
    'rock': {'fire': 2, 'ice': 2, 'fighting': 0.5, 'ground': 0.5, 'flying': 2, 'bug': 2, 'steel': 0.5},
    'ghost': {'normal': 0, 'psychic': 2, 'ghost': 2, 'dark': 0.5, 'steel': 0.5},
    'dragon': {'dragon': 2, 'steel': 0.5},
    'dark': {'fighting': 0.5, 'psychic': 2, 'ghost': 2, 'dark': 0.5, 'steel': 0.5},
    'steel': {'fire': 0.5, 'water': 0.5, 'electric': 0.5, 'ice': 2, 'rock': 2, 'steel': 0.5},
}

PHYSICAL_TYPES = {'normal', 'fighting', 'flying', 'poison', 'ground', 'rock', 'bug', 'ghost', 'steel'}
SPECIAL_TYPES = {'fire', 'water', 'grass', 'electric', 'psychic', 'ice', 'dragon', 'dark'}

TYPE_COLORS = {
    'Normal': ('#A8A878', '#FFFFFF'),
    'Fire': ('#F08030', '#FFFFFF'),
    'Water': ('#6890F0', '#FFFFFF'),
    'Electric': ('#F8D030', '#000000'),
    'Grass': ('#78C850', '#FFFFFF'),
    'Ice': ('#98D8D8', '#000000'),
    'Fighting': ('#C03028', '#FFFFFF'),
    'Poison': ('#A040A0', '#FFFFFF'),
    'Ground': ('#E0C068', '#FFFFFF'),
    'Flying': ('#A890F0', '#FFFFFF'),
    'Psychic': ('#F85888', '#FFFFFF'),
    'Bug': ('#A8B820', '#FFFFFF'),
    'Rock': ('#B8A038', '#FFFFFF'),
    'Ghost': ('#705898', '#FFFFFF'),
    'Dragon': ('#7038F8', '#FFFFFF'),
    'Dark': ('#705848', '#FFFFFF'),
    'Steel': ('#B8B8D0', '#000000'),
    '???': ('#68A090', '#FFFFFF'),
}

MY_TEAM = [
    {
        'species': 'Slaking',
        'item': 'Choice Band',
        'ability': 'Truant',
        'moves': ['Double-Edge', 'Hyper Beam', 'Earthquake', 'Shadow Ball'],
        'hp': '225',
        'atk': '233',
        'def': '120',
        'spa': '103',
        'spd': '78',
        'speed': '152'
    },
    {
        'species': 'Gengar',
        'item': 'Lum Berry',
        'ability': 'Levitate',
        'moves': ['Perish Song', 'Mean Look', 'Protect', 'Destiny Bond'],
        'hp': '165',
        'atk': '76',
        'def': '71',
        'spa': '150',
        'spd': '94',
        'speed': '173'
    },
    {
        'species': 'Wobbuffet',
        'item': 'Leftovers',
        'ability': 'Shadow Tag',
        'moves': ['Counter', 'Mirror Coat', 'Encore', 'Destiny Bond'],
        'hp': '297',
        'atk': '47',
        'def': '100',
        'spa': '53',
        'spd': '90',
        'speed': '51'
    }
]

class PokemonCard(QFrame):
    clicked = Signal(str)

    def __init__(self, species, image_path, parent=None):
        super().__init__(parent)
        self.species = species
        self.setFrameShape(QFrame.StyledPanel)
        self.setFixedSize(140, 150)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QFrame { background-color: #f0f0f0; border-radius: 10px; border: 1px solid #ccc; }")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)
        
        # Image Label
        self.img_label = QLabel()
        self.img_label.setAlignment(Qt.AlignCenter)
        self.img_label.setFixedSize(120, 100)
        self.img_label.setStyleSheet("border: none;")
        self.img_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            self.img_label.setPixmap(pixmap.scaled(self.img_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.img_label.setText("No Image")
            self.img_label.setStyleSheet("border: 1px dashed #999; color: #999;")
            
        layout.addWidget(self.img_label)
        
        # Name Label
        self.name_label = QLabel(species)
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setFont(QFont("Arial", 10, QFont.Bold))
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet("border: none;")
        self.name_label.setAttribute(Qt.WA_TransparentForMouseEvents)
        layout.addWidget(self.name_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.species)
        super().mousePressEvent(event)

class PokemonDetailDialog(QDialog):
    def __init__(self, species, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"{species} - Sets")
        self.setMinimumSize(1050, 750)
        self.resize(1050, 750)
        
        layout = QVBoxLayout(self)
        
        # 1. Available Sets Section (Top)
        title_label = QLabel(f"Available Sets for {species}")
        title_label.setFont(QFont("Arial", 14, QFont.Bold))
        layout.addWidget(title_label)
        
        self.table = QTableWidget()
        self.table.setColumnCount(13)
        self.table.setHorizontalHeaderLabels([
            "Item", "Abil", "M1", "M2", "M3", "M4", "HP", "Atk", "Def", "SpA", "SpD", "Spd", "Dis"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents) # Item
        # Make stats columns thinner
        for i in range(6, 12):
            self.table.horizontalHeader().setSectionResizeMode(i, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(12, QHeaderView.ResizeToContents) # Disable
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.cellClicked.connect(self.on_cell_clicked)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.table, stretch=2)
        
        # 2. My Team Section (Middle, Horizontal)
        team_frame = QFrame()
        team_frame.setFrameShape(QFrame.StyledPanel)
        team_v_layout = QVBoxLayout(team_frame)
        team_v_layout.setContentsMargins(5, 5, 5, 5)
        
        team_title = QLabel("My Team")
        team_title.setFont(QFont("Arial", 12, QFont.Bold))
        team_v_layout.addWidget(team_title)

        team_h_layout = QHBoxLayout()
        team_v_layout.addLayout(team_h_layout)

        # Separate widgets for each team member (Horizontal List)
        self.team_widgets = {}
        for member in MY_TEAM:
            m_species = member['species']
            m_frame = QFrame()
            m_frame.setFrameShape(QFrame.StyledPanel)
            m_layout = QVBoxLayout(m_frame)
            m_layout.setContentsMargins(5, 5, 5, 5)
            m_layout.setSpacing(2)
            
            # Header: Species and Ability
            header_layout = QHBoxLayout()
            name_label = QLabel(f"<b>{m_species}</b> ({member['ability']})")
            speed_label = QLabel(f"Speed: {member['speed']}")
            speed_label.setAlignment(Qt.AlignRight)
            header_layout.addWidget(name_label)
            header_layout.addStretch()
            header_layout.addWidget(speed_label)
            m_layout.addLayout(header_layout)
            
            # Moves and Damage
            m_widgets = {'moves': [], 'worst_rec': None, 'speed_label': speed_label}
            for move_name in member['moves']:
                row_layout = QHBoxLayout()
                move_btn = QPushButton(move_name)
                move_btn.setFixedWidth(120)
                move_btn.setStyleSheet("text-align: left; padding-left: 5px;")
                
                m_data = get_move_data_global(move_name)
                if m_data:
                    m_type = m_data.get('gen3_type', '???').capitalize()
                    bg_color, text_color = TYPE_COLORS.get(m_type, ('#FFFFFF', '#000000'))
                    move_btn.setStyleSheet(f"background-color: {bg_color}; color: {text_color}; text-align: left; padding-left: 5px; font-weight: bold;")
                
                dmg_label = QLabel("0.0% - 0.0%")
                dmg_label.setAlignment(Qt.AlignRight)
                dmg_label.setMinimumWidth(100)
                
                row_layout.addWidget(move_btn)
                row_layout.addWidget(dmg_label)
                m_layout.addLayout(row_layout)
                
                move_btn.clicked.connect(lambda checked=False, s=m_species, m=move_name: self.on_move_clicked(s, m))
                m_widgets['moves'].append((move_btn, dmg_label))
            
            # Worst Case Received
            rec_layout = QHBoxLayout()
            rec_btn = QPushButton("Worst Dmg Rec:")
            rec_btn.setFlat(True)
            rec_btn.setStyleSheet("text-align: left; font-weight: bold;")
            rec_val = QLabel("0.0% - 0.0%")
            rec_val.setAlignment(Qt.AlignRight)
            rec_val.setMinimumWidth(100)
            rec_layout.addWidget(rec_btn)
            rec_layout.addWidget(rec_val)
            m_layout.addLayout(rec_layout)
            
            rec_btn.clicked.connect(lambda checked=False, s=m_species: self.on_worst_rec_clicked(s))
            m_widgets['worst_rec'] = rec_val
            
            # Opponent Moves (visible only when individual set is selected)
            opp_moves_container = QWidget()
            opp_moves_layout = QVBoxLayout(opp_moves_container)
            opp_moves_layout.setContentsMargins(0, 0, 0, 0)
            opp_moves_layout.setSpacing(2)
            m_layout.addWidget(opp_moves_container)
            m_widgets['opp_moves_container'] = opp_moves_container
            m_widgets['opp_moves_layout'] = opp_moves_layout
            m_widgets['opp_moves_labels'] = [] # List of (move_btn, dmg_label)
            opp_moves_container.hide()
            
            team_h_layout.addWidget(m_frame)
            self.team_widgets[m_species] = m_widgets
        
        layout.addWidget(team_frame, stretch=0)
        
        # 3. Stat Modifiers UI (Bottom, Horizontal)
        self.species = species
        self.setup_stat_modifiers(layout)

        self.selected_moves = set()
        self.selected_set_index = -1
        self.all_sets = []
        self.filtered_sets = []
        
        self.worst_case_attackers = {} # To store info for debugging
        self.load_sets(species)
        
        # Ensure clicking the background clears focus from spin boxes
        self.setFocusPolicy(Qt.ClickFocus)
        
    def mousePressEvent(self, event):
        # Clear focus when clicking on the dialog background
        if self.focusWidget():
            self.focusWidget().clearFocus()
        super().mousePressEvent(event)

    def setup_stat_modifiers(self, parent_layout):
        mod_frame = QFrame()
        mod_frame.setFocusPolicy(Qt.ClickFocus)
        mod_frame.setFrameShape(QFrame.StyledPanel)
        mod_layout = QHBoxLayout(mod_frame)
        mod_layout.setContentsMargins(5, 5, 5, 5)
        
        # Main layout for the entire section
        main_mod_layout = QVBoxLayout()
        header = QLabel("Stat Modifiers")
        header.setFont(QFont("Arial", 12, QFont.Bold))
        main_mod_layout.addWidget(header)
        
        # Horizontal layout for the content (Stats on left, Toggles/Weather on right)
        content_layout = QHBoxLayout()
        
        # Stat Grid: Flipped orientation (Stats horizontal)
        grid = QGridLayout()
        grid.setSpacing(5)
        
        stats = ["Atk", "Def", "SpA", "SpD", "Spd"]
        for j, stat in enumerate(stats):
            grid.addWidget(QLabel(stat), 0, j + 1, Qt.AlignCenter)
            
        grid.addWidget(QLabel(self.species), 1, 0)
        grid.addWidget(QLabel("My Team"), 2, 0)
        
        self.attacker_mods = {}
        self.defender_mods = {}
        
        for j, stat in enumerate(stats):
            atk_spin = QSpinBox()
            def_spin = QSpinBox()
            atk_spin.setRange(-6, 6)
            def_spin.setRange(-6, 6)
            atk_spin.setValue(0)
            def_spin.setValue(0)
            atk_spin.setFixedWidth(70)
            def_spin.setFixedWidth(70)
            atk_spin.setAlignment(Qt.AlignCenter)
            def_spin.setAlignment(Qt.AlignCenter)
            
            # Use a stylesheet to ensure the buttons are on the right and the layout is compact
            spin_style = """
                QSpinBox {
                    padding-right: 20px;
                }
                QSpinBox::up-button {
                    subcontrol-origin: border;
                    subcontrol-position: top right;
                    width: 20px;
                }
                QSpinBox::down-button {
                    subcontrol-origin: border;
                    subcontrol-position: bottom right;
                    width: 20px;
                }
            """
            atk_spin.setStyleSheet(spin_style)
            def_spin.setStyleSheet(spin_style)
            
            atk_spin.valueChanged.connect(self.update_team_damage)
            def_spin.valueChanged.connect(self.update_team_damage)
            
            grid.addWidget(atk_spin, 1, j + 1)
            grid.addWidget(def_spin, 2, j + 1)
            
            self.attacker_mods[stat.lower()] = atk_spin
            self.defender_mods[stat.lower()] = def_spin
        
        # Add checkboxes in-line with the stat rows
        self.reflect_check = QCheckBox("Reflect")
        self.reflect_check.stateChanged.connect(self.update_team_damage)
        grid.addWidget(self.reflect_check, 1, len(stats) + 1)
        
        self.light_screen_check = QCheckBox("Light Screen")
        self.light_screen_check.stateChanged.connect(self.update_team_damage)
        grid.addWidget(self.light_screen_check, 1, len(stats) + 2)
        
        self.burn_check = QCheckBox("Burn")
        self.burn_check.stateChanged.connect(self.update_team_damage)
        grid.addWidget(self.burn_check, 2, len(stats) + 1)

        # Weather Dropdown: Now in the grid, spanning two rows for vertical centering
        self.weather_combo = QComboBox()
        self.weather_combo.addItem("No Weather", "none")
        self.weather_combo.addItem("Sun", "sun")
        self.weather_combo.addItem("Rain", "rain")
        self.weather_combo.addItem("Sandstorm", "sandstorm")
        self.weather_combo.addItem("Hail", "hail")
        self.weather_combo.currentIndexChanged.connect(self.update_team_damage)
        self.weather_combo.setFixedWidth(110)
        grid.addWidget(self.weather_combo, 1, len(stats) + 3, 2, 1, Qt.AlignVCenter)
            
        content_layout.addLayout(grid)
        content_layout.addStretch(1)
        
        main_mod_layout.addLayout(content_layout)
        mod_layout.addLayout(main_mod_layout)
        
        parent_layout.addWidget(mod_frame, stretch=0)

    def load_sets(self, species):
        csv_path = 'frontier_pokemon_clean.csv'
        if not os.path.exists(csv_path):
            return
            
        df = pd.read_csv(csv_path)
        sets_df = df[df['Species'] == species]
        
        # Store all sets for filtering
        self.all_sets = []
        for _, row in sets_df.iterrows():
            self.all_sets.append({
                'item': str(row.get('Item', '')),
                'ability': str(row.get(' Ability', '')),
                'moves': [
                    str(row.get('Move 1', '')),
                    str(row.get('Move 2', '')),
                    str(row.get('Move 3', '')),
                    str(row.get('Move 4', ''))
                ],
                'speed': str(row.get('Spe', '')),
                'disabled': False,
                'stats': {
                    'hp': int(row.get('HP', 0)),
                    'atk': int(row.get('Atk', 0)),
                    'def': int(row.get('Def', 0)),
                    'spa': int(row.get('SpA', 0)),
                    'spd': int(row.get('SpD', 0))
                }
            })
        
        # Team sets
        self.apply_filter()

    def apply_filter(self):
        self.filtered_sets = []
        
        if self.selected_set_index != -1 and self.selected_set_index < len(self.all_sets):
            self.filtered_sets = [self.all_sets[self.selected_set_index]]
        else:
            for s in self.all_sets:
                # Check if all selected moves are in the set
                if all(m in s['moves'] for m in self.selected_moves):
                    self.filtered_sets.append(s)
        
        # Calculate max/min stats for bolding (only for enabled sets)
        stat_keys = ['hp', 'atk', 'def', 'spa', 'spd']
        stats_summary = {}
        enabled_filtered_sets = [s for s in self.filtered_sets if not s.get('disabled', False)]
        if enabled_filtered_sets:
            for k in stat_keys:
                vals = [s['stats'].get(k, 0) for s in enabled_filtered_sets]
                stats_summary[k] = {'max': max(vals), 'min': min(vals)}
            
            # Speed is handled separately as it's a string in the set
            speed_vals = [int(s['speed']) for s in enabled_filtered_sets if s['speed'].isdigit()]
            if speed_vals:
                stats_summary['speed'] = {'max': max(speed_vals), 'min': min(speed_vals)}
            else:
                stats_summary['speed'] = {'max': 0, 'min': 0}

        self.table.setRowCount(len(self.filtered_sets))
        for i, s in enumerate(self.filtered_sets):
            self.set_table_row(self.table, i, s['item'], s['ability'], s['moves'], s['speed'], attacker_stats=s['stats'], stats_summary=stats_summary, is_disabled=s.get('disabled', False))
                
        self.update_team_damage()

    def update_team_damage(self):
        self.worst_case_attackers = {}
        for i, team_member in enumerate(MY_TEAM):
            m_species = team_member['species']
            m_widgets = self.team_widgets[m_species]
            
            # 1. Calculate Damage Output / Special logic
            if m_species == 'Slaking':
                move_results, worst_attacker_info = self.calculate_slaking_move_damages(team_member)
                self.worst_case_attackers[i] = worst_attacker_info
                
                for m_idx, res in enumerate(move_results):
                    min_dmg, max_dmg = res['min'], res['max']
                    text = f"{min_dmg:.1f}% - {max_dmg:.1f}%" if max_dmg > 0 else ""
                    
                    if 0 < max_dmg >= 100 > min_dmg:
                        chance = self.calculate_ohko_chance(min_dmg, max_dmg)
                        if chance > 0:
                            text += f" ({chance:.1f}% OHKO)"

                    _, dmg_label = m_widgets['moves'][m_idx]
                    dmg_label.setText(text)
                    if min_dmg >= 100:
                        dmg_label.setStyleSheet("color: #008000; font-weight: bold;")
                    elif min_dmg >= 50:
                        dmg_label.setStyleSheet("color: #FF8C00; font-weight: bold;")
                    else:
                        dmg_label.setStyleSheet("")
            elif m_species == 'Wobbuffet':
                min_dmg_taken, max_dmg_taken, best_move_taken, attacker_info = self.calculate_worst_case_damage(team_member)
                self.worst_case_attackers[i] = attacker_info
                
                # Counter/Mirror Coat logic
                m_data = get_move_data_global(best_move_taken)
                is_physical = m_data.get('gen3_type', '').lower() in PHYSICAL_TYPES if m_data else True
                
                wob_hp = int(team_member['hp'])
                min_flat = min_dmg_taken * wob_hp / 100
                max_flat = max_dmg_taken * wob_hp / 100
                
                c_min = min_flat * 2
                c_max = max_flat * 2
                
                opp_hp = attacker_info['stats']['hp'] if (attacker_info and 'stats' in attacker_info) else 100
                
                c_min_pct = (c_min / opp_hp) * 100
                c_max_pct = (c_max / opp_hp) * 100
                
                move_used = "Counter" if is_physical else "Mirror Coat"
                
                # Check for immunities: Counter (Fighting) vs Ghost, Mirror Coat (Psychic) vs Dark
                opp_types = POKEMON_DATA.get(self.species, {}).get('types', [])
                is_immune = False
                if move_used == "Counter" and "ghost" in [t.lower() for t in opp_types]:
                    is_immune = True
                elif move_used == "Mirror Coat" and "dark" in [t.lower() for t in opp_types]:
                    is_immune = True
                
                if is_immune:
                    c_min_pct = 0.0
                    c_max_pct = 0.0
                
                text = f"{c_min_pct:.1f}% - {c_max_pct:.1f}% ({best_move_taken})" if max_dmg_taken > 0 else ""

                if not is_immune and 0 < c_max_pct >= 100 > c_min_pct:
                    chance = self.calculate_ohko_chance(c_min_pct, c_max_pct)
                    if chance > 0:
                        text = f"{c_min_pct:.1f}% - {c_max_pct:.1f}% ({chance:.1f}% OHKO, {best_move_taken})"

                # Update moves based on which one is relevant
                for move_btn, dmg_label in m_widgets['moves']:
                    m_name = move_btn.text()
                    if m_name == move_used:
                        if max_dmg_taken > 0:
                            dmg_label.setText(text)
                            if is_immune:
                                dmg_label.setStyleSheet("color: #FF0000; font-weight: bold;") # Red for 0% damage
                            elif c_min_pct >= 100:
                                dmg_label.setStyleSheet("color: #008000; font-weight: bold;")
                            elif c_min_pct >= 50:
                                dmg_label.setStyleSheet("color: #FF8C00; font-weight: bold;")
                            else:
                                dmg_label.setStyleSheet("")
                        else:
                            dmg_label.setText("")
                            dmg_label.setStyleSheet("")
                    else:
                        # Non-damaging moves (Encore, Destiny Bond) or non-matching Counter/Mirror Coat
                        dmg_label.setText("")
                        dmg_label.setStyleSheet("")
            elif m_species == 'Gengar':
                # Gengar has no attacking moves in this set
                for move_btn, dmg_label in m_widgets['moves']:
                    dmg_label.setText("")
                    dmg_label.setStyleSheet("")
            
            # 2. Calculate Worst Damage Received
            min_dmg_rec, max_dmg_rec, best_move_rec, _ = self.calculate_worst_case_damage(team_member)
            rec_text = f"{min_dmg_rec:.1f}% - {max_dmg_rec:.1f}% ({best_move_rec})" if max_dmg_rec > 0 else "0.0%"
            
            if 0 < max_dmg_rec >= 100 > min_dmg_rec:
                chance = self.calculate_ohko_chance(min_dmg_rec, max_dmg_rec)
                if chance > 0:
                    rec_text = f"{min_dmg_rec:.1f}% - {max_dmg_rec:.1f}% ({chance:.1f}% OHKO, {best_move_rec})"

            rec_val = m_widgets['worst_rec']
            rec_val.setText(rec_text)
            if min_dmg_rec >= 100:
                rec_val.setStyleSheet("color: #FF0000; font-weight: bold;")
            elif min_dmg_rec >= 50:
                rec_val.setStyleSheet("color: #FF8C00; font-weight: bold;")
            else:
                rec_val.setStyleSheet("font-weight: bold;")

            # 3. Individual Set Opponent Moves
            if self.selected_set_index != -1:
                opp_set = self.all_sets[self.selected_set_index]
                opp_moves = self._calculate_set_damage(team_member, specific_set=opp_set, return_all_moves=True)
                
                # Clear existing labels
                while m_widgets['opp_moves_layout'].count():
                    item = m_widgets['opp_moves_layout'].takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()
                    elif item.layout():
                        # Recursively clear layout
                        def clear_layout(l):
                            while l.count():
                                inner_item = l.takeAt(0)
                                if inner_item.widget():
                                    inner_item.widget().deleteLater()
                                elif inner_item.layout():
                                    clear_layout(inner_item.layout())
                        clear_layout(item.layout())
                
                m_widgets['opp_moves_labels'] = []
                
                for res in opp_moves:
                    row_layout = QHBoxLayout()
                    m_name = res['move']
                    m_data = res['move_data']
                    
                    move_btn = QPushButton(m_name)
                    move_btn.setFixedWidth(120)
                    move_btn.setStyleSheet("text-align: left; padding-left: 5px;")
                    if m_data:
                        m_type = m_data.get('gen3_type', '???').capitalize()
                        bg_color, text_color = TYPE_COLORS.get(m_type, ('#FFFFFF', '#000000'))
                        move_btn.setStyleSheet(f"background-color: {bg_color}; color: {text_color}; text-align: left; padding-left: 5px; font-weight: bold;")
                    
                    min_pct, max_pct = res['min'], res['max']
                    text = f"{min_pct:.1f}% - {max_pct:.1f}%" if max_pct > 0 else "0.0%"
                    
                    if 0 < max_pct >= 100 > min_pct:
                        chance = self.calculate_ohko_chance(min_pct, max_pct)
                        if chance > 0:
                            text += f" ({chance:.1f}% OHKO)"
                    
                    dmg_label = QLabel(text)
                    dmg_label.setAlignment(Qt.AlignRight)
                    dmg_label.setMinimumWidth(100)
                    if min_pct >= 100:
                        dmg_label.setStyleSheet("color: #FF0000; font-weight: bold;")
                    elif min_pct >= 50:
                        dmg_label.setStyleSheet("color: #FF8C00; font-weight: bold;")
                    else:
                        dmg_label.setStyleSheet("font-weight: bold;")
                        
                    row_layout.addWidget(move_btn)
                    row_layout.addWidget(dmg_label)
                    m_widgets['opp_moves_layout'].addLayout(row_layout)
                    m_widgets['opp_moves_labels'].append((move_btn, dmg_label))
                
                m_widgets['opp_moves_container'].show()
            else:
                m_widgets['opp_moves_container'].hide()

            # 4. Update Speed Color
            m_base_speed = int(team_member['speed'])
            
            def get_stat_mod(stage):
                if stage == 0: return 1.0
                elif stage > 0: return (2 + stage) / 2.0
                else: return 2.0 / (2 - stage)

            # My team speed mod (defender_mods for "My Team" row)
            m_speed_mod = get_stat_mod(self.defender_mods['spd'].value())
            m_speed = int(m_base_speed * m_speed_mod)
            
            # Opponent speed mod (attacker_mods for opponent row)
            opp_speed_mod = get_stat_mod(self.attacker_mods['spd'].value())

            active_sets = [s for s in self.filtered_sets if not s.get('disabled', False)]
            if not active_sets:
                m_widgets['speed_label'].setStyleSheet("")
            else:
                faster_count = 0
                slower_count = 0
                for s in active_sets:
                    opp_speed = int(int(s['speed']) * opp_speed_mod)
                    if m_speed > opp_speed:
                        faster_count += 1
                    elif m_speed < opp_speed:
                        slower_count += 1
                
                if faster_count == len(active_sets):
                    # Faster than all
                    m_widgets['speed_label'].setStyleSheet("color: #008000; font-weight: bold;") # Green
                elif slower_count == len(active_sets):
                    # Slower than all
                    m_widgets['speed_label'].setStyleSheet("color: #FF0000; font-weight: bold;") # Red
                else:
                    # Equal to some OR mix of faster and slower
                    m_widgets['speed_label'].setStyleSheet("color: #FF8C00; font-weight: bold;") # Amber (Orange)
            
            # Update speed label text to show modified speed if changed
            if m_speed_mod != 1.0:
                m_widgets['speed_label'].setText(f"Speed: {m_speed} ({m_base_speed})")
            else:
                m_widgets['speed_label'].setText(f"Speed: {m_base_speed}")

    def calculate_slaking_move_damages(self, team_member):
        # Calculate damage for each move against the "worst case" (bulkiest) opponent for Slaking overall.
        # We first find the bulkiest set as before, then return damages for all moves against it.
        
        active_sets = [s for s in self.filtered_sets if not s.get('disabled', False)]
        if not active_sets:
            return [{'min': 0, 'max': 0, 'move': m} for m in team_member['moves']], None
            
        def get_mod(stage):
            if stage >= 0: return (2 + stage, 2)
            else: return (2, 2 - stage)

        atk_stage = self.defender_mods['atk'].value()
        spa_stage = self.defender_mods['spa'].value()
        def_stage = self.attacker_mods['def'].value()
        spd_stage = self.attacker_mods['spd'].value()

        slaking_stats = {'atk': int(team_member['atk']), 'spa': int(team_member['spa']), 'hp': int(team_member['hp'])}
        slaking_ability = team_member['ability'].lower().strip()
        slaking_item = team_member['item'].lower().strip()
        slaking_types = POKEMON_DATA.get('Slaking', {}).get('types', [])

        set_best_damages = []
        for s in active_sets:
            defender_stats = s['stats']
            def_hp = defender_stats['hp']
            def_types = POKEMON_DATA.get(self.species, {}).get('types', [])
            
            max_avg_dmg = -1
            best_move_info = None

            for move_name in team_member['moves']:
                m_data = get_move_data_global(move_name)
                if not m_data: continue
                
                # Special case for OHKO moves
                if move_name in ['Sheer Cold', 'Guillotine', 'Horn Drill', 'Fissure']:
                    damage = def_hp
                    if damage > max_avg_dmg:
                        max_avg_dmg = damage
                        best_move_info = {'min': damage, 'max': damage, 'move': move_name, 'hp': def_hp}
                    continue

                power = m_data.get('gen3_power')
                if not power or power <= 0: continue
                
                m_type = m_data.get('gen3_type', '').lower()
                is_physical = m_type in PHYSICAL_TYPES
                A = slaking_stats['atk'] if is_physical else slaking_stats['spa']
                D = defender_stats['def' if is_physical else 'spd']

                if is_physical:
                    num, den = get_mod(atk_stage); A = A * num // den
                    num, den = get_mod(def_stage); D = D * num // den
                else:
                    num, den = get_mod(spa_stage); A = A * num // den
                    num, den = get_mod(spd_stage); D = D * num // den

                if slaking_item == 'choice band' and is_physical: A = A * 15 // 10
                
                # Burn modifier (for my Slaking)
                if is_physical and slaking_ability != 'guts' and self.burn_check.isChecked():
                    A //= 2
                    if A < 1: A = 1
                
                if move_name in ['Selfdestruct', 'Explosion']:
                    D //= 2
                    if D < 1: D = 1

                base_damage = (2 * 50 // 5) + 2
                damage = (base_damage * power * A // D) // 50 + 2
                
                weather = self.weather_combo.currentData()
                if weather == "rain":
                    if m_type == "water": damage = damage * 15 // 10
                    elif m_type == "fire": damage //= 2
                elif weather == "sun":
                    if m_type == "fire": damage = damage * 15 // 10
                    elif m_type == "water": damage //= 2
                
                if m_type in [t.lower() for t in slaking_types]: damage = damage * 15 // 10
                
                eff = 1.0
                for t in def_types: eff *= TYPE_EFFECTIVENESS.get(m_type, {}).get(t.lower(), 1.0)
                
                # Defender Ability
                def_ability = s.get('ability', '').lower().strip()
                ability_mult = 1.0
                if def_ability == 'levitate' and m_type == 'ground':
                    ability_mult = 0
                elif def_ability == 'thick fat' and (m_type == 'fire' or m_type == 'ice'):
                    ability_mult = 0.5
                elif def_ability == 'water absorb' and m_type == 'water':
                    ability_mult = 0
                elif def_ability == 'volt absorb' and m_type == 'electric':
                    ability_mult = 0
                elif def_ability == 'flash fire' and m_type == 'fire':
                    ability_mult = 0
                elif def_ability == 'wonder guard' and eff <= 1.0:
                    ability_mult = 0

                damage = int(damage * eff)
                damage = int(damage * ability_mult)
                
                if damage > max_avg_dmg:
                    max_avg_dmg = damage
                    best_move_info = {'min': (damage * 85 // 100), 'max': damage, 'move': move_name, 'hp': def_hp}

            set_best_damages.append(best_move_info)

        # Find the set where Slaking's best move does the least percentage damage
        worst_idx = 0
        min_worst_pct = float('inf')
        for idx, d in enumerate(set_best_damages):
            pct = d['min'] / d['hp'] if d['hp'] > 0 else 0
            if pct < min_worst_pct:
                min_worst_pct = pct
                worst_idx = idx
        
        worst_set = self.filtered_sets[worst_idx]
        defender_stats = worst_set['stats']
        def_hp = defender_stats['hp']
        def_types = POKEMON_DATA.get(self.species, {}).get('types', [])
        
        # Now calculate for ALL moves against this worst_set
        move_results = []
        # We need to store full info for debugging the move that was clicked
        detailed_move_info = {}

        for move_name in team_member['moves']:
            m_data = get_move_data_global(move_name)
            if not m_data:
                move_results.append({'min': 0, 'max': 0})
                continue
            
            # Special case for OHKO moves
            if move_name in ['Sheer Cold', 'Guillotine', 'Horn Drill', 'Fissure']:
                move_results.append({'min': def_hp, 'max': def_hp})
                detailed_move_info[move_name] = {
                    'attacker_stat': 0,
                    'defender_stat': 0,
                    'power': 0,
                    'base_damage_step': def_hp,
                    'damage_after_ad': def_hp,
                    'stab_bonus': 10,
                    'effectiveness': 1.0,
                    'ability_mult': 1.0,
                    'attacker_is_user': True,
                    'is_ohko': True
                }
                continue

            power = m_data.get('gen3_power')
            if not power or power <= 0:
                move_results.append({'min': 0, 'max': 0})
                continue
            
            m_type = m_data.get('gen3_type', '').lower()
            is_physical = m_type in PHYSICAL_TYPES
            A = slaking_stats['atk'] if is_physical else slaking_stats['spa']
            D = defender_stats['def' if is_physical else 'spd']
            
            # Re-apply mods for detailed info
            if is_physical:
                num, den = get_mod(atk_stage); A_mod = A * num // den
                num, den = get_mod(def_stage); D_mod = D * num // den
            else:
                num, den = get_mod(spa_stage); A_mod = A * num // den
                num, den = get_mod(spd_stage); D_mod = D * num // den
            
            A_final = A_mod
            if slaking_item == 'choice band' and is_physical: A_final = A_final * 15 // 10

            # Burn modifier (for my Slaking)
            if is_physical and self.burn_check.isChecked():
                A_final //= 2
                if A_final < 1: A_final = 1

            D_final = D_mod
            if move_name in ['Selfdestruct', 'Explosion']:
                D_final //= 2
                if D_final < 1: D_final = 1

            base_damage = (2 * 50 // 5) + 2
            damage = (base_damage * power * A_final // D_final) // 50 + 2
            
            weather = self.weather_combo.currentData()
            if weather == "rain":
                if m_type == "water": damage = damage * 15 // 10
                elif m_type == "fire": damage //= 2
            elif weather == "sun":
                if m_type == "fire": damage = damage * 15 // 10
                elif m_type == "water": damage //= 2
            
            stab_bonus = 15 if m_type in [t.lower() for t in slaking_types] else 10
            if stab_bonus == 15: damage = damage * 15 // 10
            
            eff = 1.0
            for t in def_types: eff *= TYPE_EFFECTIVENESS.get(m_type, {}).get(t.lower(), 1.0)
            
            # Defender Ability
            def_ability = worst_set.get('ability', '').lower().strip()
            ability_mult = 1.0
            if def_ability == 'levitate' and m_type == 'ground':
                ability_mult = 0
            elif def_ability == 'thick fat' and (m_type == 'fire' or m_type == 'ice'):
                ability_mult = 0.5
            elif def_ability == 'water absorb' and m_type == 'water':
                ability_mult = 0
            elif def_ability == 'volt absorb' and m_type == 'electric':
                ability_mult = 0
            elif def_ability == 'flash fire' and m_type == 'fire':
                ability_mult = 0
            elif def_ability == 'wonder guard' and eff <= 1.0:
                ability_mult = 0

            damage = int(damage * eff)
            damage = int(damage * ability_mult)
            
            min_dmg = (damage * 85 // 100)
            max_dmg = damage
            
            move_results.append({
                'min': (min_dmg / def_hp) * 100 if def_hp > 0 else 0,
                'max': (max_dmg / def_hp) * 100 if def_hp > 0 else 0
            })
            
            detailed_move_info[move_name] = {
                'species': self.species,
                'stats': defender_stats,
                'ability': worst_set.get('ability', ''),
                'item': worst_set.get('item', ''),
                'move': move_name,
                'move_data': m_data,
                'A': A_final,
                'D': D_final,
                'base_damage_step': base_damage,
                'damage_after_ad': (base_damage * power * A_final // D_final) // 50 + 2,
                'stab_bonus': stab_bonus,
                'effectiveness': eff,
                'ability_mult': ability_mult,
                'attacker_is_user': True
            }

        return move_results, detailed_move_info

    def calculate_slaking_best_damage(self, team_member):
        # "Note that the attack will have to be calculated on each of the filtered sets, 
        # and we should be choosing the outcome which is the best move against the worst case"
        # I interpret "worst case" as the opponent set that is hardest to kill (takes least damage from Slaking's best move)
        
        overall_min_best = float('inf')
        overall_max_best = 0
        final_best_move = "None"
        
        active_sets = [s for s in self.filtered_sets if not s.get('disabled', False)]
        if not active_sets:
            return 0, 0, "None", None

        # Get Stat Modifiers (Defender's mods apply to Frontier Pokemon here as they are defending)
        def get_mod(stage):
            if stage >= 0:
                return (2 + stage, 2)
            else:
                return (2, 2 - stage)

        atk_stage = self.defender_mods['atk'].value() # My Slaking's Atk stage
        spa_stage = self.defender_mods['spa'].value()
        def_stage = self.attacker_mods['def'].value() # Frontier Pokemon's Def stage
        spd_stage = self.attacker_mods['spd'].value()

        slaking_stats = {
            'atk': int(team_member['atk']),
            'spa': int(team_member['spa']),
            'hp': int(team_member['hp'])
        }
        slaking_ability = team_member['ability'].lower().strip()
        slaking_item = team_member['item'].lower().strip()
        slaking_types = POKEMON_DATA.get('Slaking', {}).get('types', [])

        set_best_damages = []

        for s in active_sets:
            defender_stats = s['stats']
            def_hp = defender_stats['hp']
            def_ability = s.get('ability', '').lower().strip()
            def_item = s.get('item', '').lower().strip()
            def_types = POKEMON_DATA.get(self.species, {}).get('types', [])
            
            best_move_for_this_set = "None"
            max_avg_dmg = -1
            best_min_max = (0, 0)

            for move_name in team_member['moves']:
                m_data = get_move_data_global(move_name)
                if not m_data: continue
                
                # Special case for OHKO moves
                if move_name in ['Sheer Cold', 'Guillotine', 'Horn Drill', 'Fissure']:
                    damage = def_hp
                    if damage > max_avg_dmg:
                        max_avg_dmg = damage
                        best_min_max = (damage, damage)
                        best_move_for_this_set = move_name
                    continue

                power = m_data.get('gen3_power')
                if not power or power <= 0: continue
                
                m_type = m_data.get('gen3_type', '').lower()
                is_physical = m_type in PHYSICAL_TYPES
                
                A = slaking_stats['atk'] if is_physical else slaking_stats['spa']
                D = defender_stats['def' if is_physical else 'spd']

                # Apply Stat Modifiers
                if is_physical:
                    num, den = get_mod(atk_stage)
                    A = A * num // den
                    num, den = get_mod(def_stage)
                    D = D * num // den
                else:
                    num, den = get_mod(spa_stage)
                    A = A * num // den
                    num, den = get_mod(spd_stage)
                    D = D * num // den

                # Attacker Item (Slaking has Choice Band)
                if slaking_item == 'choice band' and is_physical:
                    A = A * 15 // 10
                
                # Defender Ability / Item
                if def_item == 'metal powder' and is_physical and self.species == 'Ditto':
                    D *= 2
                
                if move_name in ['Selfdestruct', 'Explosion']:
                    D //= 2
                    if D < 1: D = 1
                
                # Burn
                if is_physical and self.burn_check.isChecked():
                    A //= 2
                    if A < 1: A = 1

                base_damage = (2 * 50 // 5) + 2
                damage = (base_damage * power * A // D) // 50 + 2
                
                # Screens (Apply to Frontier defender if we have them? No, screens are for My Team)
                # Weather
                weather = self.weather_combo.currentData()
                if weather == "rain":
                    if m_type == "water": damage = damage * 15 // 10
                    elif m_type == "fire": damage //= 2
                elif weather == "sun":
                    if m_type == "fire": damage = damage * 15 // 10
                    elif m_type == "water": damage //= 2
                
                # STAB
                if m_type in [t.lower() for t in slaking_types]:
                    damage = damage * 15 // 10
                
                # Type Effectiveness
                eff = 1.0
                for t in def_types:
                    eff *= TYPE_EFFECTIVENESS.get(m_type, {}).get(t.lower(), 1.0)
                
                # Defender Ability
                ability_mult = 1.0
                if def_ability == 'levitate' and m_type == 'ground':
                    ability_mult = 0
                elif def_ability == 'thick fat' and (m_type == 'fire' or m_type == 'ice'):
                    ability_mult = 0.5
                elif def_ability == 'water absorb' and m_type == 'water':
                    ability_mult = 0
                elif def_ability == 'volt absorb' and m_type == 'electric':
                    ability_mult = 0
                elif def_ability == 'flash fire' and m_type == 'fire':
                    ability_mult = 0
                elif def_ability == 'wonder guard' and eff <= 1.0:
                    ability_mult = 0

                damage = int(damage * eff)
                damage = int(damage * ability_mult)
                
                if damage > max_avg_dmg:
                    max_avg_dmg = damage
                    best_move_for_this_set = move_name
                    best_min_max = (damage * 85 // 100, damage)

            set_best_damages.append({
                'min': best_min_max[0],
                'max': best_min_max[1],
                'move': best_move_for_this_set,
                'hp': def_hp
            })

        # "choosing the outcome which is the best move against the worst case"
        # Find the set where Slaking's best move does the least percentage damage
        worst_set = min(set_best_damages, key=lambda x: x['min'] / x['hp'] if x['hp'] > 0 else 0)
        
        worst_attacker_info = {
            'species': self.species, # The species from the frontier being defended
            'stats': {
                'hp': worst_set['hp'],
                'atk': 0, 'def': 0, 'spa': 0, 'spd': 0 # Not strictly needed for Slaking debug display but for consistency
            }
        }
        
        return (worst_set['min'] / worst_set['hp']) * 100, (worst_set['max'] / worst_set['hp']) * 100, worst_set['move'], worst_attacker_info

    def calculate_worst_case_damage(self, team_member, specific_set=None):
        return self._calculate_set_damage(team_member, specific_set)

    def _calculate_set_damage(self, team_member, specific_set=None, return_all_moves=False):
        overall_max_dmg = 0
        overall_min_dmg = 0
        overall_best_move = "None"
        overall_attacker_info = None
        
        all_move_results = []
        
        defender_types = POKEMON_DATA.get(team_member['species'], {}).get('types', [])
        attacker_types = POKEMON_DATA.get(self.species, {}).get('types', [])
        
        def_ability = team_member.get('ability', '').lower().strip()
        def_item = team_member.get('item', '').lower().strip()

        # Get Stat Modifiers
        def get_mod(stage):
            if stage >= 0:
                return (2 + stage, 2)
            else:
                return (2, 2 - stage)

        atk_stage = self.attacker_mods['atk'].value()
        spa_stage = self.attacker_mods['spa'].value()
        atk_def_stage = self.attacker_mods['def'].value()
        atk_spd_stage = self.attacker_mods['spd'].value()
        def_stage = self.defender_mods['def'].value()
        spd_stage = self.defender_mods['spd'].value()
        def_atk_stage = self.defender_mods['atk'].value()
        def_spa_stage = self.defender_mods['spa'].value()
        
        if specific_set:
            target_sets = [specific_set]
        else:
            target_sets = [s for s in self.filtered_sets if not s.get('disabled', False)]
        
        for s in target_sets:
            attacker_stats = s['stats']
            atk_ability = s.get('ability', '').lower().strip()
            atk_item = s.get('item', '').lower().strip()
            
            for move_name in s['moves']:
                m_data = get_move_data_global(move_name)
                if not m_data: continue
                
                # Special case for OHKO moves
                if move_name in ['Sheer Cold', 'Guillotine', 'Horn Drill', 'Fissure']:
                    # OHKO moves always do 100% HP damage
                    # In Gen 3, OHKO moves don't hit if target is higher level, 
                    # but here all are likely level 50 or 100.
                    # They also don't hit if the type effectiveness is 0 (e.g. Fissure on Flying).
                    
                    effectiveness = 1.0
                    m_type = m_data.get('gen3_type', '').lower()
                    for d_type in defender_types:
                        eff = TYPE_EFFECTIVENESS.get(m_type, {}).get(d_type, 1.0)
                        effectiveness *= eff
                    
                    # Also check Wonder Guard and Levitate
                    ability_mult = 1.0
                    if def_ability == 'wonder guard' and effectiveness <= 1.0:
                        ability_mult = 0
                    if def_ability == 'levitate' and m_type == 'ground':
                        ability_mult = 0
                    
                    if effectiveness > 0 and ability_mult > 0:
                        max_percent = 100.0
                        min_percent = 100.0
                        if min_percent > overall_min_dmg:
                            overall_max_dmg = max_percent
                            overall_min_dmg = min_percent
                            overall_best_move = move_name
                            overall_attacker_info = {
                                'species': self.species,
                                'stats': attacker_stats,
                                'ability': atk_ability,
                                'item': atk_item,
                                'move': move_name,
                                'move_data': m_data,
                                'A': 0,
                                'D': 0,
                                'base_damage_step': 0,
                                'damage_after_ad': 0,
                                'stab_bonus': 10,
                                'effectiveness': effectiveness,
                                'ability_mult': ability_mult,
                                'is_ohko': True
                            }
                        
                        if return_all_moves:
                            all_move_results.append({
                                'move': move_name,
                                'min': min_percent,
                                'max': max_percent,
                                'move_data': m_data
                            })
                    continue

                power = m_data.get('gen3_power')
                if not power or power <= 0: continue
                
                m_type = m_data.get('gen3_type', '').lower()
                is_physical = m_type in PHYSICAL_TYPES
                
                A = attacker_stats['atk'] if is_physical else attacker_stats['spa']
                D = int(team_member['def' if is_physical else 'spd'])

                # Apply Stat Modifiers
                if is_physical:
                    num, den = get_mod(atk_stage)
                    A = A * num // den
                    num, den = get_mod(def_stage)
                    D = D * num // den
                else:
                    num, den = get_mod(spa_stage)
                    A = A * num // den
                    num, den = get_mod(spd_stage)
                    D = D * num // den

                # Attacker Ability Modifiers
                if is_physical:
                    if atk_ability == 'huge power' or atk_ability == 'pure power':
                        A *= 2
                
                # Attacker Item Modifiers
                if atk_item == 'choice band' and is_physical:
                    A = A * 15 // 10
                elif atk_item == 'soul dew' and not is_physical:
                    if self.species in ['Latios', 'Latias']:
                        A = A * 15 // 10
                elif atk_item == 'deepseatooth' and not is_physical:
                    if self.species == 'Clamperl':
                        A *= 2
                elif atk_item == 'light ball':
                    if self.species == 'Pikachu':
                        A *= 2
                elif atk_item == 'thick club' and is_physical:
                    if self.species in ['Cubone', 'Marowak']:
                        A *= 2
                
                # Defender Ability Modifiers
                if not is_physical:
                    if def_ability == 'huge power' or def_ability == 'pure power':
                        # This is usually for Attack, but just in case there's a typo in my logic
                        pass

                # Defender Item Modifiers
                if def_item == 'soul dew' and not is_physical:
                    if team_member['species'] in ['Latios', 'Latias']:
                        D = D * 15 // 10
                elif def_item == 'deepseascale' and not is_physical:
                    if team_member['species'] == 'Clamperl':
                        D *= 2
                elif def_item == 'metal powder' and is_physical:
                    if team_member['species'] == 'Ditto':
                        D *= 2
                
                # Check for Self-Destruct / Explosion (Gen 3 halves Defense)
                if move_name in ['Selfdestruct', 'Explosion']:
                    D //= 2
                    if D < 1: D = 1
                
                # Gen 3 Damage formula with intermediate rounding
                base_damage = (2 * 50 // 5) + 2
                damage = (base_damage * power * A // D) // 50 + 2
                
                # Screens (Defender)
                if is_physical and self.reflect_check.isChecked():
                    damage //= 2
                elif not is_physical and self.light_screen_check.isChecked():
                    damage //= 2
                
                # Weather
                weather = self.weather_combo.currentData()
                if weather == "rain":
                    if m_type == "water":
                        damage = damage * 15 // 10
                    elif m_type == "fire":
                        damage //= 2
                    elif move_name == "SolarBeam":
                        damage //= 2
                elif weather == "sun":
                    if m_type == "fire":
                        damage = damage * 15 // 10
                    elif m_type == "water":
                        damage //= 2
                elif weather in ["sandstorm", "hail"]:
                    if move_name == "SolarBeam":
                        damage //= 2
                
                # Type-boosting items (1.1x)
                type_boost_items = {
                    'silk scarf': 'normal',
                    'charcoal': 'fire',
                    'mystic water': 'water',
                    'sea incense': 'water',
                    'wave incense': 'water',
                    'magnet': 'electric',
                    'miracle seed': 'grass',
                    'nevermeltice': 'ice',
                    'black belt': 'fighting',
                    'poison barb': 'poison',
                    'soft sand': 'ground',
                    'sharp beak': 'flying',
                    'twistedspoon': 'psychic',
                    'silverpowder': 'bug',
                    'hard stone': 'rock',
                    'spell tag': 'ghost',
                    'dragon fang': 'dragon',
                    'blackglasses': 'dark',
                    'metal coat': 'steel',
                }
                if type_boost_items.get(atk_item) == m_type:
                    damage = damage * 11 // 10

                stab_bonus = 15 if m_type in attacker_types else 10
                
                effectiveness = 1.0
                for d_type in defender_types:
                    eff = TYPE_EFFECTIVENESS.get(m_type, {}).get(d_type, 1.0)
                    effectiveness *= eff
                
                # Convert effectiveness to a multiplier that we can use with integer math if possible,
                # but since it can be 0.25, 0.5, 1.0, 2.0, 4.0, we'll keep it as float
                # and floor the final result after each major multiplier step as per Gen 3.
                
                # Defender Ability Modifiers
                ability_mult = 1.0
                if def_ability == 'levitate' and m_type == 'ground':
                    ability_mult = 0
                elif def_ability == 'thick fat' and (m_type == 'fire' or m_type == 'ice'):
                    ability_mult = 0.5
                elif def_ability == 'water absorb' and m_type == 'water':
                    ability_mult = 0
                elif def_ability == 'volt absorb' and m_type == 'electric':
                    ability_mult = 0
                elif def_ability == 'flash fire' and m_type == 'fire':
                    ability_mult = 0
                elif def_ability == 'wonder guard':
                    # Wonder Guard only allows super effective hits
                    if effectiveness <= 1.0:
                        ability_mult = 0
                
                # Apply multipliers one by one with flooring
                current_damage = damage
                if stab_bonus == 15:
                    current_damage = current_damage * 15 // 10
                
                current_damage = int(current_damage * effectiveness)
                current_damage = int(current_damage * ability_mult)
                
                max_final_damage = current_damage
                min_final_damage = max_final_damage * 85 // 100

                max_percent = (max_final_damage / int(team_member['hp'])) * 100
                min_percent = (min_final_damage / int(team_member['hp'])) * 100
                
                if min_percent > overall_min_dmg:
                    overall_max_dmg = max_percent
                    overall_min_dmg = min_percent
                    overall_best_move = move_name
                    overall_attacker_info = {
                        'species': self.species,
                        'stats': attacker_stats,
                        'ability': atk_ability,
                        'item': atk_item,
                        'move': move_name,
                        'move_data': m_data,
                        'A': A,
                        'D': D,
                        'base_damage_step': base_damage,
                        'damage_after_ad': (base_damage * power * A // D) // 50 + 2,
                        'stab_bonus': stab_bonus,
                        'effectiveness': effectiveness,
                        'ability_mult': ability_mult
                    }

                if return_all_moves:
                    all_move_results.append({
                        'move': move_name,
                        'min': min_percent,
                        'max': max_percent,
                        'move_data': m_data
                    })
                    
        if return_all_moves:
            return all_move_results
            
        return overall_min_dmg, overall_max_dmg, overall_best_move, overall_attacker_info

    def calculate_ohko_chance(self, min_percent, max_percent):
        if max_percent < 100:
            return 0
        if min_percent >= 100:
            return 100
        
        # In Gen 3, damage is (damage * roll // 100) where roll is 85..100
        # There are 16 possible outcomes.
        # min_percent is at roll=85, max_percent is at roll=100.
        # We want to find how many rolls R in {85..100} result in max_percent * R // 100 >= 100
        
        count = 0
        for roll in range(85, 101):
            if max_percent * roll // 100 >= 100:
                count += 1
        return (count / 16) * 100

    def on_cell_clicked(self, row, col):
        # Move columns are 2, 3, 4, 5
        if 2 <= col <= 5:
            item = self.table.item(row, col)
            if item:
                move_name = item.text()
                if move_name in self.selected_moves:
                    self.selected_moves.remove(move_name)
                else:
                    self.selected_moves.add(move_name)
                # Clear individual set filter when move filtering
                self.selected_set_index = -1
                self.apply_filter()
        else:
            # Find which set this row corresponds to in all_sets
            clicked_set = self.filtered_sets[row]
            
            # Find the index of this set in all_sets
            new_index = -1
            for idx, s in enumerate(self.all_sets):
                if s == clicked_set:
                    new_index = idx
                    break
            
            if self.selected_set_index == new_index:
                # Deselect if clicking the same set
                self.selected_set_index = -1
            else:
                self.selected_set_index = new_index
            
            self.apply_filter()

    def on_move_clicked(self, species, move_name):
        # Find which team member this is
        team_member = None
        team_idx = -1
        for i, member in enumerate(MY_TEAM):
            if member['species'] == species:
                team_member = member
                team_idx = i
                break
        
        if not team_member:
            return

        attacker_info = self.worst_case_attackers.get(team_idx)
        if not attacker_info:
            print("No damage data available.")
            return

        if species == 'Slaking':
            attacker_info = attacker_info.get(move_name)
        elif species == 'Wobbuffet':
            # Wobbuffet's Counter/Mirror Coat logic
            if move_name not in ["Counter", "Mirror Coat"]:
                print(f"No specific damage calculation for {move_name}")
                return
            # The attacker_info stored for Wobbuffet is the one that triggered the best Counter/Mirror Coat
            pass
        else:
            print(f"No specific damage calculation for {move_name}")
            return

        if attacker_info:
            self.print_debug_damage(team_member, attacker_info)

    def on_worst_rec_clicked(self, species):
        # Find which team member this is
        team_member = None
        for member in MY_TEAM:
            if member['species'] == species:
                team_member = member
                break
        
        if not team_member:
            return

        # calculate_worst_case_damage returns (min_dmg, max_dmg, best_move, attacker_info)
        _, _, _, attacker_info = self.calculate_worst_case_damage(team_member)
        if attacker_info:
            self.print_debug_damage(team_member, attacker_info)

    def print_debug_damage(self, team_member, attacker_info):
        print("\n" + "="*50)
        # Check if it's a user attacking (Slaking case)
        if attacker_info.get('attacker_is_user'):
             print(f"DEBUG DAMAGE CALCULATION: {team_member['species']} using {attacker_info['move']} against {attacker_info['species']}")
        else:
             print(f"DEBUG DAMAGE CALCULATION: {attacker_info['species']} vs {team_member['species']}")
        print("="*50)
        print(f"DEFENDER ({team_member['species']}):")
        print(f"  HP: {team_member['hp']}")
        print(f"  Atk: {team_member['atk']}  Def: {team_member['def']}")
        print(f"  SpA: {team_member['spa']}  SpD: {team_member['spd']}")
        print(f"  Ability: {team_member['ability']}")
        print(f"  Types: {POKEMON_DATA.get(team_member['species'], {}).get('types', [])}")
        
        print(f"\nATTACKER ({attacker_info['species']}):")
        print(f"  HP: {attacker_info['stats']['hp']}")
        print(f"  Atk: {attacker_info['stats']['atk']}  Def: {attacker_info['stats']['def']}")
        print(f"  SpA: {attacker_info['stats']['spa']}  SpD: {attacker_info['stats']['spd']}")
        print(f"  Ability: {attacker_info['ability']}")
        print(f"  Types: {POKEMON_DATA.get(attacker_info['species'], {}).get('types', [])}")
        
        print(f"\nMOVE: {attacker_info['move']}")
        m_data = attacker_info['move_data']
        print(f"  Power: {m_data.get('gen3_power')}  Type: {m_data.get('gen3_type')}  Class: {'Physical' if m_data.get('gen3_type').lower() in PHYSICAL_TYPES else 'Special'}")
        
        print(f"\nCALCULATION DETAILS:")
        if attacker_info.get('is_ohko'):
            print(f"  OHKO Move: 100% Damage")
        else:
            print(f"  A (Attacker Stat): {attacker_info['A']}")
            print(f"  D (Defender Stat): {attacker_info['D']}")
            print(f"  Base Damage Step (2*L/5+2): {attacker_info['base_damage_step']}")
            print(f"  Damage (after power, A/D, /50 + 2): {attacker_info['damage_after_ad']}")
        print(f"  STAB Bonus: {attacker_info['stab_bonus']/10}x")
        print(f"  Type Effectiveness: {attacker_info['effectiveness']}x")
        print(f"  Ability Multiplier: {attacker_info['ability_mult']}x")
        
        # Re-calculate step by step for debug output
        if attacker_info.get('is_ohko'):
            max_final = int(team_member['hp'])
        else:
            curr = attacker_info['damage_after_ad']
            if attacker_info['stab_bonus'] == 15:
                curr = curr * 15 // 10
            curr = int(curr * attacker_info['effectiveness'])
            curr = int(curr * attacker_info['ability_mult'])
            max_final = curr

        min_final = max_final * 85 // 100 if not attacker_info.get('is_ohko') else max_final
        print(f"  Final Damage Range: {min_final} - {max_final}")
        print(f"  Final % Range: {(min_final/int(team_member['hp']))*100:.2f}% - {(max_final/int(team_member['hp']))*100:.2f}%")
        print("="*50 + "\n")

    def set_table_row(self, table, row_idx, item_name, ability, move_names, speed, species_name=None, attacker_stats=None, stats_summary=None, is_disabled=False):
        col_offset = 0
        
        # If species_name is provided, it goes in the first column
        if species_name is not None:
            table.setItem(row_idx, 0, QTableWidgetItem(species_name))
            col_offset = 1

        # Create row items
        row_items = []

        # Create item image label
        item_label = QLabel()
        item_label.setAlignment(Qt.AlignCenter)
        item_label.setToolTip(item_name)
        
        safe_name = item_name.replace("'", "").replace("-", "_").replace(" ", "_")
        image_path = os.path.join('item_images', f"{safe_name}.png")
        
        if os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            item_label.setPixmap(pixmap.scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            item_label.setText(item_name)
        
        table.setCellWidget(row_idx, col_offset, item_label)
        
        # Abbreviate ability if it's too long
        display_ability = ability
        if len(ability) > 12:
            display_ability = ability[:10] + ".."
            
        abil_item = QTableWidgetItem(display_ability)
        abil_item.setToolTip(ability)
        abil_item.setTextAlignment(Qt.AlignCenter)
        
        # Highlight Soundproof in red
        if "soundproof" in ability.lower():
            abil_item.setForeground(QColor("#FF0000"))
            font = abil_item.font()
            font.setBold(True)
            abil_item.setFont(font)
            
        table.setItem(row_idx, col_offset + 1, abil_item)
        row_items.append(abil_item)
        
        for m_idx, move_name in enumerate(move_names):
            item = QTableWidgetItem(move_name)
            item.setTextAlignment(Qt.AlignCenter)
            
            m_data = get_move_data_global(move_name)
            
            if m_data:
                m_type = m_data.get('gen3_type', '???').capitalize()
                bg_color, text_color = TYPE_COLORS.get(m_type, ('#FFFFFF', '#000000'))
                item.setBackground(QColor(bg_color))
                item.setForeground(QColor(text_color))
            
            # Highlight selected moves
            if move_name in self.selected_moves and table == self.table:
                font = item.font()
                font.setBold(True)
                font.setUnderline(True)
                item.setFont(font)
            
            table.setItem(row_idx, col_offset + 2 + m_idx, item)
            row_items.append(item)
            
        # Stats
        if attacker_stats:
            stats = ["hp", "atk", "def", "spa", "spd"]
            for s_idx, s_key in enumerate(stats):
                val_int = attacker_stats.get(s_key, 0)
                val = str(val_int)
                s_item = QTableWidgetItem(val)
                s_item.setTextAlignment(Qt.AlignCenter)
                
                # Bold if it's the maximum and not tied for all sets
                if stats_summary and s_key in stats_summary:
                    summary = stats_summary[s_key]
                    if val_int == summary['max'] and summary['max'] > summary['min']:
                        font = s_item.font()
                        font.setBold(True)
                        s_item.setFont(font)
                
                table.setItem(row_idx, col_offset + 6 + s_idx, s_item)
                row_items.append(s_item)

        # Speed (Last column)
        speed_item = QTableWidgetItem(speed)
        speed_item.setTextAlignment(Qt.AlignCenter)
        
        # Bold speed if it's the maximum and not tied for all sets
        if stats_summary and 'speed' in stats_summary and speed.isdigit():
            speed_val = int(speed)
            summary = stats_summary['speed']
            if speed_val == summary['max'] and summary['max'] > summary['min']:
                font = speed_item.font()
                font.setBold(True)
                speed_item.setFont(font)
                
        table.setItem(row_idx, col_offset + 11, speed_item)
        row_items.append(speed_item)

        # Disable Icon
        if table == self.table:
            dis_btn = QPushButton("✅")
            dis_btn.setCheckable(True)
            dis_btn.setChecked(is_disabled)
            dis_btn.setToolTip("Disable set from calculations")
            dis_btn.setFixedSize(30, 30)
            if is_disabled:
                dis_btn.setText("❌")
                dis_btn.setStyleSheet("background-color: #ffcccc;")
                for item in row_items:
                    item.setForeground(QColor("#999999"))
            else:
                dis_btn.setText("✅")
                dis_btn.setStyleSheet("background-color: #ccffcc;")
            
            # Find the original index in all_sets
            original_idx = -1
            current_set = self.filtered_sets[row_idx]
            for idx, s in enumerate(self.all_sets):
                if s is current_set:
                    original_idx = idx
                    break
            
            dis_btn.clicked.connect(lambda checked, idx=original_idx: self.toggle_disable_set(idx))
            
            container = QWidget()
            cont_layout = QHBoxLayout(container)
            cont_layout.addWidget(dis_btn)
            cont_layout.setContentsMargins(0, 0, 0, 0)
            cont_layout.setAlignment(Qt.AlignCenter)
            table.setCellWidget(row_idx, col_offset + 12, container)

    def toggle_disable_set(self, set_idx):
        if 0 <= set_idx < len(self.all_sets):
            self.all_sets[set_idx]['disabled'] = not self.all_sets[set_idx].get('disabled', False)
            self.apply_filter()

class BattleFrontierApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pokemon Emerald Battle Frontier")
        self.setMinimumSize(1200, 720) # Widescreen aspect ratio 
        
        self.pokemon_data = self.load_data()
        self.filtered_data = self.pokemon_data.copy()
        
        self.card_width = 140
        self.card_height = 150
        self.spacing = 15
        
        self.current_page = 0
        
        self.init_ui()
        # Delay the first grid update until the layout is calculated
        QTimer.singleShot(0, self.update_grid)

    def load_data(self):
        # Load unique species from the cleaned CSV
        csv_path = 'frontier_pokemon_clean.csv'
        if not os.path.exists(csv_path):
            print(f"Error: {csv_path} not found.")
            return []
            
        df = pd.read_csv(csv_path)
        # Drop duplicates based on species to get a clean list
        unique_df = df.drop_duplicates(subset=['Species']).copy()
        # Filter out Dragonite and Tyranitar as they are not available at Level 50
        unique_df = unique_df[~unique_df['Species'].isin(['Dragonite', 'Tyranitar'])]
        # Sort by 'Species' alphabetically
        unique_df = unique_df.sort_values(by='Species')
        
        pokemon_list = []
        images_dir = 'pokemon_images'
        
        for _, row in unique_df.iterrows():
            species = row['Species']
            entry = row['Entry']
            # Search for image file (case-insensitive and handle extensions)
            image_filename = f"{species}.jpg"
            image_path = os.path.join(images_dir, image_filename)
            
            pokemon_list.append({
                'species': species,
                'entry': entry,
                'image_path': image_path
            })
            
        return pokemon_list

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        self.layout = QVBoxLayout(main_widget)
        
        # Header / Search
        header_layout = QHBoxLayout()
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search for a Pokemon species...")
        self.search_bar.setMinimumHeight(40)
        self.search_bar.setStyleSheet("font-size: 16px; padding-left: 10px;")
        self.search_bar.textChanged.connect(self.on_search_changed)
        header_layout.addWidget(self.search_bar)
        self.layout.addLayout(header_layout)
        
        # Alphabet Navigation
        alphabet_layout = QHBoxLayout()
        alphabet_layout.setSpacing(2)
        for letter in string.ascii_uppercase:
            btn = QPushButton(letter)
            btn.setFixedWidth(30)
            btn.setMinimumHeight(30)
            btn.setStyleSheet("""
                QPushButton {
                    font-weight: bold;
                    background-color: #f0f0f0;
                    border: 1px solid #ccc;
                    border-radius: 4px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
            """)
            btn.clicked.connect(lambda checked, l=letter: self.jump_to_letter(l))
            alphabet_layout.addWidget(btn)
        self.layout.addLayout(alphabet_layout)
        
        # Grid Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_widget = QWidget()
        self.grid_layout = QGridLayout(self.scroll_widget)
        self.grid_layout.setSpacing(15)
        self.scroll_area.setWidget(self.scroll_widget)
        self.layout.addWidget(self.scroll_area)
        
        # Pagination Footer
        footer_layout = QHBoxLayout()
        self.prev_btn = QPushButton("Previous")
        self.prev_btn.setMinimumHeight(35)
        self.prev_btn.clicked.connect(self.prev_page)
        
        self.page_label = QLabel("Page 1 of 1")
        self.page_label.setAlignment(Qt.AlignCenter)
        
        self.next_btn = QPushButton("Next")
        self.next_btn.setMinimumHeight(35)
        self.next_btn.clicked.connect(self.next_page)
        
        footer_layout.addWidget(self.prev_btn)
        footer_layout.addWidget(self.page_label)
        footer_layout.addWidget(self.next_btn)
        self.layout.addLayout(footer_layout)

    def on_search_changed(self, text):
        search_text = text.lower().strip()
        if not search_text:
            self.filtered_data = self.pokemon_data.copy()
        else:
            self.filtered_data = [p for p in self.pokemon_data if search_text in p['species'].lower()]
        
        self.current_page = 0
        self.update_grid()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_grid()

    def update_grid(self):
        # Clear current grid
        for i in reversed(range(self.grid_layout.count())): 
            item = self.grid_layout.itemAt(i)
            if item.widget():
                item.widget().setParent(None)
            
        # Calculate how many cards fit
        available_width = self.scroll_area.viewport().width() - 20 # Small margin
        available_height = self.scroll_area.viewport().height() - 20 # Small margin
        
        if available_width <= 0 or available_height <= 0:
            return
            
        cols = max(1, available_width // (self.card_width + self.spacing))
        rows = max(1, available_height // (self.card_height + self.spacing))
        
        page_size = cols * rows
        
        start_idx = self.current_page * page_size
        # If current page is now out of bounds due to resize, snap back
        if start_idx >= len(self.filtered_data) and len(self.filtered_data) > 0:
            self.current_page = max(0, (len(self.filtered_data) - 1) // page_size)
            start_idx = self.current_page * page_size

        end_idx = start_idx + page_size
        page_items = self.filtered_data[start_idx:end_idx]
        
        # Populate grid
        for i, p_info in enumerate(page_items):
            row = i // cols
            col = i % cols
            card = PokemonCard(p_info['species'], p_info['image_path'])
            card.clicked.connect(self.show_pokemon_detail)
            self.grid_layout.addWidget(card, row, col)
            
        # Update pagination status
        total_pages = max(1, (len(self.filtered_data) + page_size - 1) // page_size)
        self.page_label.setText(f"Page {self.current_page + 1} of {total_pages}")
        
        self.prev_btn.setEnabled(self.current_page > 0)
        self.next_btn.setEnabled(end_idx < len(self.filtered_data))

    def next_page(self):
        # Need to recalculate page_size here too
        cols = max(1, (self.scroll_area.viewport().width() - 20) // (self.card_width + self.spacing))
        rows = max(1, (self.scroll_area.viewport().height() - 20) // (self.card_height + self.spacing))
        page_size = cols * rows
        
        if (self.current_page + 1) * page_size < len(self.filtered_data):
            self.current_page += 1
            self.update_grid()
            self.scroll_area.verticalScrollBar().setValue(0)

    def prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self.update_grid()
            self.scroll_area.verticalScrollBar().setValue(0)

    def show_pokemon_detail(self, species):
        dialog = PokemonDetailDialog(species, self)
        dialog.exec()

    def jump_to_letter(self, letter):
        # Find the first Pokemon in filtered_data that starts with 'letter'
        index = -1
        for i, p_info in enumerate(self.filtered_data):
            if p_info['species'].upper().startswith(letter):
                index = i
                break
        
        if index != -1:
            # Calculate page_size based on current view
            available_width = self.scroll_area.viewport().width() - 20
            available_height = self.scroll_area.viewport().height() - 20
            
            if available_width > 0 and available_height > 0:
                cols = max(1, available_width // (self.card_width + self.spacing))
                rows = max(1, available_height // (self.card_height + self.spacing))
                page_size = cols * rows
                
                self.current_page = index // page_size
                self.update_grid()
                self.scroll_area.verticalScrollBar().setValue(0)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BattleFrontierApp()
    window.show()
    sys.exit(app.exec())
