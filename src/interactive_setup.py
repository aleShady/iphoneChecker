"""
Setup interattivo con selezione multipla colori
"""
import json
from typing import Dict, Optional, List
from iphone_database import iPhoneDatabase

class InteractiveSetup:
    """Gestisce il setup interattivo del bot"""
    
    # Mappa città -> codici postali
    CITY_POSTCODES = {
        'tokyo': {
            'name': '東京 (Tokyo)',
            'postcodes': ['150-0001', '100-0005', '160-0022'],
            'description': 'Cerca in: Shibuya, Omotesando, Shinjuku, Marunouchi, Ginza'
        },
        'osaka': {
            'name': '大阪 (Osaka)',
            'postcodes': ['542-0086', '530-0001'],
            'description': 'Cerca in: Shinsaibashi, Umeda'
        },
        'kyoto': {
            'name': '京都 (Kyoto)',
            'postcodes': ['604-8031'],
            'description': 'Cerca in: Kyoto'
        },
        'fukuoka': {
            'name': '福岡 (Fukuoka)',
            'postcodes': ['810-0001'],
            'description': 'Cerca in: Tenjin'
        },
        'nagoya': {
            'name': '名古屋 (Nagoya)',
            'postcodes': ['460-0008'],
            'description': 'Cerca in: Sakae'
        }
    }
    
    def __init__(self):
        self.config = {}
        self.db = iPhoneDatabase()
    
    def print_header(self, text: str):
        """Stampa header formattato"""
        print("\n" + "="*60)
        print(f"  {text}")
        print("="*60 + "\n")
    
    def select_model(self) -> str:
        """Chiede quale modello"""
        self.print_header("📱 SELEZIONA MODELLO IPHONE")
        
        models_info = iPhoneDatabase.get_all_models_info()
        models = list(models_info.keys())
        
        print("Modelli disponibili:\n")
        for i, model_key in enumerate(models, 1):
            info = models_info[model_key]
            print(f"  {i}. {info['name']}")
        
        while True:
            choice = input(f"\nSeleziona modello (1-{len(models)}): ").strip()
            
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(models):
                    selected = models[idx]
                    print(f"\n✅ Selezionato: {models_info[selected]['name']}")
                    return selected
            except ValueError:
                pass
            
            print("❌ Scelta non valida, riprova.")
    
    def select_capacity(self, model: str) -> str:
        """Chiede la capacità"""
        self.print_header("💾 SELEZIONA CAPACITÀ")
        
        models_info = iPhoneDatabase.get_all_models_info()
        capacities = models_info[model]['capacities']
        
        print(f"Capacità disponibili:\n")
        for i, cap in enumerate(capacities, 1):
            print(f"  {i}. {cap}")
        
        while True:
            choice = input(f"\nSeleziona capacità (1-{len(capacities)}): ").strip()
            
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(capacities):
                    selected = capacities[idx]
                    print(f"\n✅ Selezionato: {selected}")
                    return selected
            except ValueError:
                pass
            
            print("❌ Scelta non valida, riprova.")
    
    def select_colors(self, model: str, capacity: str) -> List[str]:
        """Chiede i colori (selezione multipla)"""
        self.print_header("🎨 SELEZIONA COLORI")
        
        colors = iPhoneDatabase.get_available_colors(model, capacity)
        
        print(f"Colori disponibili:\n")
        
        # Mostra colori con emoji
        for i, color in enumerate(colors, 1):
            emoji = {
                'Silver': '🤍',
                'Cosmic Orange': '🍊',
                'Natural Titanium': '🟤',
                'Blue Titanium': '🔵',
                'White Titanium': '⚪',
                'Black Titanium': '⚫',
                'Deep Blue': '🔵',
                'Black': '⚫',
                'White': '⚪',
                'Pink': '💗',
                'Yellow': '💛',
                'Teal': '💚'
            }.get(color, '🎨')
            
            # Mostra se è verificato
            part = iPhoneDatabase.get_part_number(model, capacity, color)
            verified = ""
            if part and part.startswith('MFY'):
                verified = " ✅"
            
            print(f"  {i}. {emoji} {color}{verified}")
        
        print(f"\n  0. Tutti i colori 🌈")
        
        print(f"\n💡 Puoi scegliere:")
        print(f"   • Un singolo numero (es: 1)")
        print(f"   • Più numeri separati da virgola (es: 1,2,5)")
        print(f"   • 0 per cercare TUTTI i colori")
        
        while True:
            choice = input(f"\nSeleziona colori: ").strip()
            
            # Opzione 0: tutti i colori
            if choice == '0':
                print(f"\n✅ Selezionati TUTTI i colori ({len(colors)} colori)")
                return colors
            
            try:
                # Dividi per virgola e converti in indici
                indices = [int(x.strip()) - 1 for x in choice.split(',')]
                
                # Verifica che tutti gli indici siano validi
                if all(0 <= idx < len(colors) for idx in indices):
                    selected = [colors[idx] for idx in indices]
                    
                    print(f"\n✅ Selezionati {len(selected)} colori:")
                    for color in selected:
                        emoji = {
                            'Silver': '🤍',
                            'Cosmic Orange': '🍊',
                            'Natural Titanium': '🟤',
                            'Blue Titanium': '🔵',
                            'White Titanium': '⚪',
                            'Black Titanium': '⚫',
                            'Deep Blue': '🔵',
                        }.get(color, '🎨')
                        print(f"   {emoji} {color}")
                    
                    return selected
                else:
                    print("❌ Uno o più numeri non validi")
            except ValueError:
                print("❌ Formato non valido. Usa numeri separati da virgola (es: 1,2,3)")
    
    def select_city(self) -> tuple:
        """Chiede la città"""
        self.print_header("📍 SELEZIONA CITTÀ")
        
        cities = list(self.CITY_POSTCODES.keys())
        
        print("Città disponibili:\n")
        for i, city_key in enumerate(cities, 1):
            city_info = self.CITY_POSTCODES[city_key]
            print(f"  {i}. {city_info['name']}")
            print(f"     {city_info['description']}")
            print()
        
        while True:
            choice = input(f"Seleziona città (1-{len(cities)}): ").strip()
            
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(cities):
                    selected_key = cities[idx]
                    city_info = self.CITY_POSTCODES[selected_key]
                    print(f"\n✅ Selezionato: {city_info['name']}")
                    return selected_key, city_info['name'], city_info['postcodes']
            except ValueError:
                pass
            
            print("❌ Scelta non valida, riprova.")
    
    def run(self) -> Dict:
        """Esegue il setup interattivo"""
        
        print("\n" + "="*60)
        print("  🍎 IPHONE AVAILABILITY BOT - SETUP")
        print("="*60)
        print("\n📋 Configuriamo il bot!\n")
        
        input("Premi INVIO per iniziare...")
        
        # 1. Modello
        model = self.select_model()
        
        # 2. Capacità
        capacity = self.select_capacity(model)
        
        # 3. Colori (multipli!)
        colors = self.select_colors(model, capacity)
        
        # 4. Città
        city_key, city_name, postcodes = self.select_city()
        
        # 5. Ottieni part numbers per tutti i colori
        self.print_header("🔍 RICERCA PART NUMBERS")
        
        models_to_search = []
        
        for color in colors:
            part_number = iPhoneDatabase.get_part_number(model, capacity, color)
            
            if not part_number:
                print(f"⚠️  Part number non trovato per: {color}")
                continue
            
            models_info = iPhoneDatabase.get_all_models_info()
            model_name = models_info[model]['name']
            
            emoji = {
                'Silver': '🤍',
                'Cosmic Orange': '🍊',
                'Natural Titanium': '🟤',
                'Blue Titanium': '🔵',
                'White Titanium': '⚪',
                'Black Titanium': '⚫',
                'Deep Blue': '🔵',
            }.get(color, '🎨')
            
            verified = "✅" if part_number.startswith('MFY') else "📝"
            
            print(f"{emoji} {color}: {part_number} {verified}")
            
            models_to_search.append({
                'name': f"{model_name} {capacity} {color} SIM-Free",
                'part_number': part_number,
                'model_type': model_name,
                'capacity': capacity,
                'color': color
            })
        
        if not models_to_search:
            print("\n❌ Nessun part number trovato!")
            return None
        
        print(f"\n✅ Trovati {len(models_to_search)} modelli da cercare\n")
        
        # Riepilogo
        self.print_header("✅ CONFIGURAZIONE COMPLETATA")
        
        models_info = iPhoneDatabase.get_all_models_info()
        model_name = models_info[model]['name']
        
        print(f"📱 Modello: {model_name} {capacity}")
        print(f"🎨 Colori: {len(colors)} colori selezionati")
        for color in colors:
            emoji = {
                'Silver': '🤍',
                'Cosmic Orange': '🍊',
                'Natural Titanium': '🟤',
                'Blue Titanium': '🔵',
                'White Titanium': '⚪',
                'Black Titanium': '⚫',
            }.get(color, '🎨')
            print(f"   {emoji} {color}")
        
        print(f"📡 SIM: SIM-Free")
        print(f"📍 Città: {city_name}")
        print(f"⏱️  Intervallo: 30 secondi\n")
        
        confirm = input("Avviare il bot? (s/n): ").strip().lower()
        
        if confirm != 's':
            print("\n❌ Setup annullato.")
            return None
        
        # Crea configurazione
        config = {
            'models': models_to_search,
            'location': {
                'city_key': city_key,
                'city_name': city_name,
                'postcodes': postcodes
            },
            'settings': {
                'check_interval': 30,
                'sim_type': 'SIM-Free'
            }
        }
        
        # Salva
        with open('.bot_config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return config


if __name__ == "__main__":
    setup = InteractiveSetup()
    config = setup.run()
    
    if config:
        print("\n✅ Configurazione salvata!")
        print("🚀 Avvia: python src\\main.py\n")