"""
Trova part numbers per iPhone 17 Pro Max con supporto SIM-Free
Aggiornato con colore Cosmic Orange
"""
import requests
from bs4 import BeautifulSoup
import json
import re

class iPhone17Finder:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
            'Accept': 'text/html,application/json'
        })
    
    def get_product_data(self):
        """Recupera i dati dei prodotti da Apple Store JP"""
        
        url = "https://www.apple.com/jp/shop/buy-iphone/iphone-17-pro-max"
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            # Apple inserisce i dati prodotto in un JSON embedded
            json_pattern = r'window\.PRODUCT_SELECTION_BOOTSTRAP\s*=\s*({.*?});'
            match = re.search(json_pattern, response.text, re.DOTALL)
            
            if match:
                product_data = json.loads(match.group(1))
                return self.parse_product_data(product_data)
            
            # Fallback: cerca direttamente i part numbers nel codice
            return self.parse_html_fallback(response.text)
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                print("❌ iPhone 17 Pro Max non trovato all'URL specificato")
                print("\n🔍 Proviamo a cercare in altre pagine...")
                return self.search_alternative_urls()
            else:
                raise
    
    def parse_product_data(self, data):
        """Parsing del JSON prodotto"""
        models = []
        
        try:
            products = data.get('products', {})
            
            for product_id, product in products.items():
                name = product.get('productTitle', '')
                part_number = product.get('partNumber', '')
                
                # Filtra solo iPhone 17 Pro Max 256GB
                if 'iPhone 17 Pro Max' in name and '256GB' in name:
                    # Determina se è SIM-Free
                    sim_free = 'SIMフリー' in name or 'SIM Free' in name
                    
                    # Estrai colore
                    color = self.extract_color(name)
                    
                    models.append({
                        'name': name,
                        'part_number': part_number,
                        'color': color,
                        'capacity': '256GB',
                        'sim_free': sim_free
                    })
            
            return models
            
        except Exception as e:
            print(f"⚠️  Errore nel parsing JSON: {e}")
            return []
    
    def parse_html_fallback(self, html):
        """Fallback: parsing HTML se JSON non disponibile"""
        models = []
        
        # Cerca pattern part number nel HTML
        part_pattern = r'data-part-number="([A-Z0-9]{8,9}\/A)"'
        parts = re.findall(part_pattern, html)
        
        # Cerca anche pattern alternativi
        if not parts:
            part_pattern = r'"partNumber":"([A-Z0-9]{8,9}\/A)"'
            parts = re.findall(part_pattern, html)
        
        # Cerca nomi prodotti associati
        name_pattern = r'data-product-title="([^"]*iPhone 17 Pro Max[^"]*256GB[^"]*)"'
        names = re.findall(name_pattern, html)
        
        if not names:
            name_pattern = r'"productTitle":"([^"]*iPhone 17 Pro Max[^"]*256GB[^"]*)"'
            names = re.findall(name_pattern, html)
        
        print(f"🔍 Trovati {len(parts)} part numbers e {len(names)} nomi prodotto\n")
        
        # Combina dati
        for i, part in enumerate(parts):
            name = names[i] if i < len(names) else f"iPhone 17 Pro Max 256GB #{i+1}"
            
            # Cerca contesto per SIM-Free
            part_index = html.find(part)
            context = html[max(0, part_index-500):min(len(html), part_index+500)]
            
            models.append({
                'name': name,
                'part_number': part,
                'color': self.extract_color(name),
                'capacity': '256GB',
                'sim_free': 'SIMフリー' in context or 'SIM Free' in context
            })
        
        return models
    
    def extract_color(self, text):
        """Estrae il colore dal nome prodotto - AGGIORNATO con Cosmic Orange"""
        # Colori iPhone 17 (incluso il nuovo Cosmic Orange!)
        colors = {
            'Cosmic Orange': 'Cosmic Orange',
            'コズミックオレンジ': 'Cosmic Orange',
            'ナチュラル': 'Natural Titanium',
            'デザート': 'Desert Titanium',
            'ブルー': 'Blue Titanium',
            'ホワイト': 'White Titanium',
            'ブラック': 'Black Titanium',
            'Natural': 'Natural Titanium',
            'Desert': 'Desert Titanium',
            'Blue': 'Blue Titanium',
            'White': 'White Titanium',
            'Black': 'Black Titanium'
        }
        
        for color_variant, standard_name in colors.items():
            if color_variant.lower() in text.lower():
                return standard_name
        
        return 'Unknown Color'
    
    def search_alternative_urls(self):
        """Prova URL alternativi se il principale fallisce"""
        alternative_urls = [
            "https://www.apple.com/jp/shop/buy-iphone",
            "https://www.apple.com/jp/iphone-17-pro",
            "https://store.apple.com/jp/buy-iphone/iphone-17-pro-max"
        ]
        
        for url in alternative_urls:
            print(f"  🔗 Provo: {url}")
            try:
                response = self.session.get(url, timeout=10)
                if response.status_code == 200 and 'iPhone 17' in response.text:
                    print(f"  ✅ Trovato!")
                    return self.parse_html_fallback(response.text)
            except:
                continue
        
        return []
    
    def interactive_selection(self):
        """Interfaccia interattiva per selezionare modelli"""
        print("="*60)
        print("🍎 CONFIGURAZIONE IPHONE 17 PRO MAX 256GB")
        print("🍊 Ricerca specifica: Cosmic Orange SIM-Free")
        print("="*60 + "\n")
        
        print("🔍 Ricerca modelli disponibili su Apple Store JP...\n")
        models = self.get_product_data()
        
        if not models:
            print("\n❌ Nessun modello trovato automaticamente!")
            print("\n💡 CONFIGURAZIONE MANUALE:")
            print("   Visita: https://www.apple.com/jp/shop/buy-iphone/iphone-17-pro-max")
            print("   Seleziona: 256GB > Cosmic Orange > SIM-Free")
            print("   Copia il part number dalla pagina\n")
            
            manual = input("Vuoi inserire manualmente il part number? (s/n): ")
            if manual.lower() == 's':
                return self.manual_configuration()
            return []
        
        print(f"✅ Trovati {len(models)} modelli\n")
        
        # Filtra SIM-Free
        sim_free_models = [m for m in models if m['sim_free']]
        
        if not sim_free_models:
            print("⚠️  Nessun modello SIM-Free trovato automaticamente!")
            print("    Mostro tutti i modelli e potrai filtrare manualmente...\n")
            sim_free_models = models
        
        # Mostra modelli
        cosmic_orange_found = False
        
        for idx, model in enumerate(sim_free_models, 1):
            sim_status = "✅ SIM-Free" if model['sim_free'] else "⚠️  Carrier"
            is_cosmic = '🍊' if 'cosmic' in model['color'].lower() else '  '
            
            print(f"{is_cosmic} {idx}. {model['name']}")
            print(f"      Colore: {model['color']}")
            print(f"      Part#: {model['part_number']}")
            print(f"      Status: {sim_status}\n")
            
            if 'cosmic' in model['color'].lower():
                cosmic_orange_found = True
        
        # Cerca specificamente Cosmic Orange
        cosmic_models = [m for m in sim_free_models if 'cosmic' in m['color'].lower() and m['sim_free']]
        
        if cosmic_models:
            print("🍊 COSMIC ORANGE TROVATO!")
            print("="*60)
            for m in cosmic_models:
                print(f"  ✅ {m['name']}")
                print(f"     Part Number: {m['part_number']}")
                print(f"     SIM-Free: {'Sì' if m['sim_free'] else 'No'}\n")
            
            auto = input("Vuoi monitorare automaticamente il Cosmic Orange? (s/n): ")
            if auto.lower() == 's':
                self.save_configuration(cosmic_models)
                return cosmic_models
        else:
            print("⚠️  Cosmic Orange non trovato automaticamente!")
            print("   Potrebbe non essere ancora disponibile o il nome è diverso.\n")
        
        # Selezione manuale
        print("\nOpzioni di selezione:")
        print("  - Inserisci il numero (es: 1)")
        print("  - 'all' per tutti i SIM-Free")
        print("  - Numeri separati da virgola (es: 1,3,5)")
        print("  - 'manual' per inserimento manuale")
        
        choice = input("\n> ").strip().lower()
        
        selected = []
        
        if choice == 'all':
            selected = sim_free_models
        elif choice == 'manual':
            return self.manual_configuration()
        else:
            try:
                indices = [int(x.strip()) for x in choice.split(',')]
                selected = [sim_free_models[i-1] for i in indices if 0 < i <= len(sim_free_models)]
            except:
                print("❌ Input non valido")
                return []
        
        # Salva configurazione
        if selected:
            self.save_configuration(selected)
        
        return selected
    
    def manual_configuration(self):
        """Configurazione manuale specifica per Cosmic Orange"""
        print("\n📝 INSERIMENTO MANUALE - iPhone 17 Pro Max 256GB Cosmic Orange")
        print("-" * 60)
        print("\n📍 Come trovare il Part Number:")
        print("   1. Vai su: https://www.apple.com/jp/shop/buy-iphone/iphone-17-pro-max")
        print("   2. Seleziona: 256GB")
        print("   3. Seleziona colore: Cosmic Orange (コズミックオレンジ)")
        print("   4. Seleziona: SIMフリー (SIM-Free)")
        print("   5. Nell'URL finale o nella pagina troverai il part number (es: MYW53J/A)\n")
        
        models = []
        
        part_num = input("Inserisci il Part Number (es: MYW53J/A): ").upper().strip()
        
        if not part_num:
            print("❌ Part number non inserito, annullo...")
            return []
        
        # Validazione formato part number
        if not re.match(r'^[A-Z0-9]{5,9}\/A$', part_num):
            print("⚠️  Il formato del part number sembra non corretto")
            print("    Dovrebbe essere tipo: MYW53J/A")
            conferma = input("    Vuoi procedere comunque? (s/n): ")
            if conferma.lower() != 's':
                return []
        
        model = {
            'name': 'iPhone 17 Pro Max 256GB Cosmic Orange SIM-Free',
            'part_number': part_num,
            'apple_part_number': part_num,
            'color': 'Cosmic Orange',
            'capacity': '256GB',
            'sim_free': True,
            'sim_type': 'SIM-Free'
        }
        
        models.append(model)
        
        print(f"\n✅ Configurato:")
        print(f"   📱 iPhone 17 Pro Max 256GB")
        print(f"   🍊 Cosmic Orange")
        print(f"   📱 SIM-Free")
        print(f"   🔢 Part#: {part_num}\n")
        
        altro = input("Vuoi aggiungere altri modelli da monitorare? (s/n): ")
        
        if altro.lower() == 's':
            while True:
                print("\n" + "-"*40)
                name = input("Nome modello (invio per terminare): ")
                if not name:
                    break
                
                part = input("Part Number: ").upper().strip()
                if not part:
                    break
                
                sim = input("SIM-Free? (s/n): ").lower() == 's'
                
                models.append({
                    'name': name,
                    'part_number': part,
                    'apple_part_number': part,
                    'color': self.extract_color(name),
                    'capacity': '256GB',
                    'sim_free': sim,
                    'sim_type': 'SIM-Free' if sim else 'Carrier'
                })
                
                print(f"  ✅ Aggiunto: {name}")
        
        self.save_configuration(models)
        return models
    
    def save_configuration(self, models):
        """Salva la configurazione in config/models.json"""
        config_data = {
            'iphone_models': [
                {
                    'name': m['name'],
                    'apple_part_number': m['part_number'],
                    'part_number': m['part_number'],
                    'color': m['color'],
                    'capacity': m['capacity'],
                    'sim_type': 'SIM-Free' if m['sim_free'] else 'Carrier'
                }
                for m in models
            ],
            'apple_stores': [
                {"name": "Tokyo Shibuya", "id": "R462"},
                {"name": "Tokyo Marunouchi", "id": "R120"},
                {"name": "Tokyo Shinjuku", "id": "R448"},
                {"name": "Osaka Shinsaibashi", "id": "R478"},
                {"name": "Kyoto", "id": "R479"},
                {"name": "Fukuoka", "id": "R508"},
                {"name": "Nagoya Sakae", "id": "R507"}
            ]
        }
        
        with open('config/models.json', 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Configurazione salvata in config/models.json!")
        print(f"   📱 {len(models)} modelli configurati")
        
        for m in models:
            print(f"   • {m['color']} ({m['part_number']})")

if __name__ == "__main__":
    finder = iPhone17Finder()
    models = finder.interactive_selection()
    
    if models:
        print("\n" + "="*60)
        print("✅ CONFIGURAZIONE COMPLETATA!")
        print("="*60)
        print("\n🍊 iPhone 17 Pro Max Cosmic Orange configurato!")
        print("\n🚀 Avvia il bot con:")
        print("   python src/main.py\n")
    else:
        print("\n❌ Configurazione annullata")