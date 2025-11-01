import requests
import json
from typing import Dict, List, Optional
from datetime import datetime
import time

class AppleStoreChecker:
    """
    Checker per disponibilità iPhone su Apple Store Giappone
    Usa ricerca per area geografica (come iphonechecker.herokuapp.com)
    """
    
    BASE_API_URL = "https://www.apple.com/jp/shop/retail/pickup-message"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'ja-JP,ja;q=0.9,en;q=0.8',
            'Referer': 'https://www.apple.com/jp/shop/buy-iphone',
            'X-Requested-With': 'XMLHttpRequest'
        })
    
    def check_availability_by_area(self, part_number: str, location: str = '150-0001') -> Dict:
        """
        Controlla disponibilità per AREA (codice postale) invece che store singolo
        Questo trova TUTTI gli store vicini, come fa iphonechecker
        
        Args:
            part_number: Codice prodotto Apple (es. MFY94J/A)
            location: Codice postale (default: 150-0001 = Shibuya, Tokyo)
        
        Returns:
            Dict con informazioni sulla disponibilità in TUTTI gli store vicini
        """
        try:
            # searchNearby=true fa cercare in TUTTI gli store vicini
            params = {
                'pl': 'true',
                'searchNearby': 'true',
                'parts.0': part_number,
                'location': location  # Codice postale invece di store ID
            }
            
            response = self.session.get(self.BASE_API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            body = data.get('body', {})
            stores_data = body.get('stores', [])
            
            availability_info = {
                'part_number': part_number,
                'checked_at': datetime.now().isoformat(),
                'search_location': location,
                'stores': [],
                'api_working': True
            }
            
            if not stores_data:
                error_msg = body.get('errorMessage', '')
                availability_info['message'] = error_msg if error_msg else 'Nessun store con disponibilità'
                return availability_info
            
            # Parsing di TUTTI gli store trovati nell'area
            for store in stores_data:
                store_info = {
                    'store_name': store.get('storeName', 'Unknown'),
                    'store_id': store.get('storeNumber', 'Unknown'),
                    'city': store.get('city', 'Unknown'),
                    'address': store.get('address', {}).get('address', 'Unknown'),
                    'postal_code': store.get('address', {}).get('postalCode', 'Unknown'),
                    'phone': store.get('phoneNumber', 'N/A'),
                    'distance': store.get('storedistance', 'N/A'),  # Distanza dallo store
                    'available': False,
                    'pickup_display': 'unavailable',
                    'pickup_quote': 'Non disponibile'
                }
                
                # Verifica disponibilità
                parts_availability = store.get('partsAvailability', {})
                if part_number in parts_availability:
                    part_info = parts_availability[part_number]
                    
                    pickup_display = part_info.get('pickupDisplay', 'unavailable')
                    store_info['available'] = pickup_display == 'available'
                    store_info['pickup_display'] = pickup_display
                    store_info['pickup_quote'] = part_info.get('pickupSearchQuote', 'N/A')
                    
                    if 'messageTypes' in part_info:
                        store_info['message_types'] = part_info['messageTypes']
                
                availability_info['stores'].append(store_info)
            
            return availability_info
            
        except Exception as e:
            return {
                'error': str(e),
                'part_number': part_number,
                'api_working': False
            }
    
    def check_availability(self, part_number: str, location: str = 'R462') -> Dict:
        """
        Backward compatibility: controlla un singolo store per ID
        """
        params = {
            'pl': 'true',
            'searchNearby': 'false',  # Non cerca nelle vicinanze
            'store': location,
            'parts.0': part_number
        }
        
        try:
            response = self.session.get(self.BASE_API_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            body = data.get('body', {})
            stores_data = body.get('stores', [])
            
            availability_info = {
                'part_number': part_number,
                'checked_at': datetime.now().isoformat(),
                'stores': [],
                'api_working': True
            }
            
            if not stores_data:
                error_msg = body.get('errorMessage', '')
                availability_info['message'] = error_msg if error_msg else 'Nessun store con disponibilità'
                return availability_info
            
            for store in stores_data:
                store_info = {
                    'store_name': store.get('storeName', 'Unknown'),
                    'store_id': store.get('storeNumber', location),
                    'city': store.get('city', 'Unknown'),
                    'available': False,
                    'pickup_display': 'unavailable',
                    'pickup_quote': 'Non disponibile'
                }
                
                parts_availability = store.get('partsAvailability', {})
                if part_number in parts_availability:
                    part_info = parts_availability[part_number]
                    
                    pickup_display = part_info.get('pickupDisplay', 'unavailable')
                    store_info['available'] = pickup_display == 'available'
                    store_info['pickup_display'] = pickup_display
                    store_info['pickup_quote'] = part_info.get('pickupSearchQuote', 'N/A')
                
                availability_info['stores'].append(store_info)
            
            return availability_info
            
        except Exception as e:
            return {
                'error': str(e),
                'part_number': part_number,
                'api_working': False
            }
    
    def get_available_models(self, models: List[Dict], search_locations: List[str] = None) -> List[Dict]:
        """
        Cerca disponibilità per AREA (come iphonechecker)
        
        Args:
            models: Lista di modelli
            search_locations: Lista di codici postali
        """
        
        if search_locations is None:
            search_locations = [
                '150-0001',  # Shibuya
                '100-0005',  # Marunouchi
                '160-0022',  # Shinjuku
            ]
        
        available = []
        seen_stores = set()  # Per evitare duplicati
        
        print(f"\n{'='*60}")
        print(f"🔍 Controllo {len(models)} modelli in {len(search_locations)} aree")
        print(f"{'='*60}\n")
        
        for model in models:
            part_number = model.get('apple_part_number') or model.get('part_number')
            
            if not part_number:
                print(f"⚠️  Modello senza part number: {model.get('name', 'Unknown')}")
                continue
            
            model_name = model.get('name', f'Model {part_number}')
            color = model.get('color', 'Unknown')
            
            print(f"📱 {model_name}")
            print(f"   🎨 {color}")
            print(f"   🔢 Part#: {part_number}\n")
            
            # Cerca in tutte le aree
            for location in search_locations:
                result = self.check_availability_by_area(part_number, location)
                
                if result.get('api_working'):
                    stores = result.get('stores', [])
                    
                    if stores:
                        print(f"   📍 Area {location}: Trovati {len(stores)} store")
                        
                        for store in stores:
                            store_key = f"{store['store_id']}_{part_number}"
                            
                            if store['available']:
                                # Evita duplicati
                                if store_key not in seen_stores:
                                    seen_stores.add(store_key)
                                    
                                    available.append({
                                        'model': model_name,
                                        'part_number': part_number,
                                        'color': color,
                                        'store': store['store_name'],
                                        'store_id': store['store_id'],
                                        'city': store['city'],
                                        'address': store.get('address', 'N/A'),
                                        'distance': store.get('distance', 'N/A'),
                                        'phone': store.get('phone', 'N/A'),
                                        'pickup_quote': store['pickup_quote'],
                                        'checked_at': result['checked_at']
                                    })
                                    
                                    print(f"      ✅ {store['store_name']}")
                                    print(f"         📍 {store.get('address', 'N/A')}")
                                    print(f"         📏 Distanza: {store.get('distance', 'N/A')}")
                                    print(f"         ⏱️  {store['pickup_quote']}")
                            else:
                                print(f"      ❌ {store['store_name']} - Non disponibile")
                    else:
                        message = result.get('message', '')
                        print(f"   ℹ️  Area {location}: {message}")
                else:
                    print(f"   ⚠️  Errore API per area {location}")
                
                # Rate limiting
                time.sleep(0.5)
            
            print()
        
        return available
    
    def test_part_number(self, part_number: str, location: str = '150-0001') -> bool:
        """Test con ricerca per area"""
        print(f"\n{'='*60}")
        print(f"🧪 TEST PART NUMBER (ricerca per area)")
        print(f"{'='*60}")
        print(f"\n📱 Part Number: {part_number}")
        print(f"📍 Area (codice postale): {location} (Shibuya, Tokyo)\n")
        
        result = self.check_availability_by_area(part_number, location)
        
        if not result.get('api_working'):
            print(f"❌ Errore API: {result.get('error')}")
            return False
        
        stores = result.get('stores', [])
        message = result.get('message', '')
        
        if not stores:
            print(f"⚠️  {message}")
            print(f"\n💡 Nessun store trovato nell'area con disponibilità")
            return True
        
        print(f"✅ Trovati {len(stores)} store nell'area!\n")
        
        for store in stores:
            status = "✅ DISPONIBILE" if store['available'] else "❌ Non disponibile"
            print(f"   📍 {store['store_name']}")
            print(f"      ID: {store['store_id']}")
            print(f"      📧 {store.get('address', 'N/A')}")
            print(f"      📏 Distanza: {store.get('distance', 'N/A')}")
            print(f"      Status: {status}")
            if store['available']:
                print(f"      ⏱️  {store['pickup_quote']}")
            print()
        
        return True


if __name__ == "__main__":
    checker = AppleStoreChecker()
    
    print("="*60)
    print("🍎 Apple Store JP - Area Search (like iphonechecker)")
    print("="*60)
    
    test_part = input("\nInserisci Part Number (default: MFY94J/A): ").strip().upper()
    if not test_part:
        test_part = "MFY94J/A"
    
    postal = input("Inserisci codice postale (default: 150-0001 Shibuya): ").strip()
    if not postal:
        postal = "150-0001"
    
    checker.test_part_number(test_part, postal)