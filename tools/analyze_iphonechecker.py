"""
Trova il part number per iPhone 17 Pro Max Silver 256GB SIM-Free
"""
import requests
import re
import json

def find_silver_part_number():
    print("="*60)
    print("🔍 RICERCA: iPhone 17 Pro Max Silver 256GB SIM-Free")
    print("="*60 + "\n")
    
    # URL base per iPhone 17 Pro Max
    url = "https://www.apple.com/jp/shop/buy-iphone/iphone-17-pro-max"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept-Language': 'ja-JP,ja;q=0.9'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        
        if response.status_code == 200:
            print("✅ Pagina caricata\n")
            
            # Cerca tutti i part numbers
            patterns = [
                r'"partNumber"\s*:\s*"([A-Z0-9]{5,9}\/[A-Z])"',
                r'product=([a-z0-9]{5,9}\/[a-z])',
            ]
            
            all_parts = set()
            for pattern in patterns:
                matches = re.findall(pattern, response.text, re.IGNORECASE)
                all_parts.update([m.upper() for m in matches])
            
            if all_parts:
                print(f"📱 Trovati {len(all_parts)} part numbers:\n")
                
                for part in sorted(all_parts):
                    # Cerca contesto
                    idx = response.text.lower().find(part.lower())
                    if idx > 0:
                        context = response.text[max(0, idx-400):min(len(response.text), idx+400)]
                        
                        is_256 = '256' in context
                        is_silver = any(x in context.lower() for x in ['silver', 'シルバー'])
                        is_pro_max = 'pro max' in context.lower() or 'promax' in context.lower()
                        is_sim_free = 'unlocked' in context.lower() or 'simフリー' in context
                        
                        markers = []
                        if is_pro_max:
                            markers.append("Pro Max")
                        if is_256:
                            markers.append("256GB")
                        if is_silver:
                            markers.append("🤍 Silver")
                        if is_sim_free:
                            markers.append("✅ SIM-Free")
                        
                        if markers:
                            marker_str = " | ".join(markers)
                            print(f"   {part}")
                            print(f"      {marker_str}\n")
                            
                            if is_silver and is_256 and is_sim_free and is_pro_max:
                                print(f"🎯 TROVATO IL SILVER PRO MAX 256GB SIM-FREE!")
                                print(f"   Part Number: {part}\n")
                                return part
            
            print("\n💡 METODO MANUALE:")
            print("1. Vai su: https://www.apple.com/jp/shop/buy-iphone/iphone-17-pro-max")
            print("2. Seleziona:")
            print("   • 256GB")
            print("   • シルバー (Silver)")
            print("   • SIMフリー")
            print("3. Guarda l'URL, troverai: ?product=XXXXXX/A")
            print("   XXXXXX/A è il part number!\n")
                        
    except Exception as e:
        print(f"❌ Errore: {e}")
    
    return None

if __name__ == "__main__":
    part = find_silver_part_number()
    
    if not part:
        print("❌ Non trovato automaticamente")
        print("\n📝 Inserisci manualmente:")
        manual = input("Part Number iPhone 17 Pro Max Silver 256GB SIM-Free: ").strip().upper()
        
        if manual and re.match(r'^[A-Z0-9]{5,9}\/[A-Z]$', manual):
            part = manual
            print(f"\n✅ Part Number inserito: {part}")
    
    if part:
        # Salva configurazione
        config = {
            "iphone_models": [
                {
                    "name": "iPhone 17 Pro Max 256GB Silver SIM-Free",
                    "apple_part_number": part,
                    "part_number": part,
                    "color": "Silver",
                    "capacity": "256GB",
                    "sim_type": "SIM-Free"
                }
            ],
            "apple_stores": [
                {"name": "Omotesando", "id": "R224"},
                {"name": "Tokyo Shibuya", "id": "R462"},
                {"name": "Tokyo Marunouchi", "id": "R120"},
                {"name": "Tokyo Shinjuku", "id": "R448"},
                {"name": "Osaka Shinsaibashi", "id": "R478"}
            ]
        }
        
        with open('config/models.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print("\n✅ Salvato in config/models.json!")
        print("\n🚀 Ora esegui: python src\\main.py\n")