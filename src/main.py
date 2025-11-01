import os
import json
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from scrapers.apple_store import AppleStoreChecker
from notifiers.telegram_bot import TelegramNotifier
from datetime import datetime
from interactive_setup import InteractiveSetup

load_dotenv()

class iPhoneBot:
    def __init__(self, config: dict = None):
        # Se non c'è config, usa il setup interattivo
        if config is None:
            config_file = Path('.bot_config.json')
            
            if config_file.exists():
                print("📄 Trovata configurazione precedente.")
                use_prev = input("Vuoi usarla? (s/n): ").strip().lower()
                
                if use_prev == 's':
                    with open(config_file, 'r', encoding='utf-8') as f:
                        config = json.load(f)
                else:
                    setup = InteractiveSetup()
                    config = setup.run()
                    
                    if not config:
                        print("❌ Setup annullato.")
                        exit(0)
            else:
                setup = InteractiveSetup()
                config = setup.run()
                
                if not config:
                    print("❌ Setup annullato.")
                    exit(0)
        
        self.config = config
        self.apple_checker = AppleStoreChecker()
        
        # Setup Telegram
        telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        telegram_chat = os.getenv('TELEGRAM_CHAT_ID')
        
        if telegram_token and telegram_chat:
            self.notifier = TelegramNotifier(token=telegram_token, chat_id=telegram_chat)
        else:
            self.notifier = None
        
        self.check_interval = config['settings']['check_interval']
        self.previous_available = set()
        
        self.show_config()
    
    def show_config(self):
        models = self.config['models']
        location = self.config['location']
        
        print("\n" + "="*60)
        print("🤖 IPHONE AVAILABILITY BOT - PRONTO")
        print("="*60)
        
        print(f"\n📱 Cercando {len(models)} modelli:")
        
        # Raggruppa per colore
        colors_set = set(m['color'] for m in models)
        
        for model in models[:3]:  # Mostra primi 3
            emoji = {
                'Silver': '🤍',
                'Cosmic Orange': '🍊',
                'Natural Titanium': '🟤',
                'Blue Titanium': '🔵',
                'White Titanium': '⚪',
                'Black Titanium': '⚫',
            }.get(model['color'], '🎨')
            
            print(f"   {emoji} {model['name']}")
        
        if len(models) > 3:
            print(f"   ... e altri {len(models) - 3} modelli")
        
        print(f"\n🎨 Colori: {len(colors_set)} varianti")
        for color in sorted(colors_set):
            emoji = {
                'Silver': '🤍',
                'Cosmic Orange': '🍊',
                'Natural Titanium': '🟤',
                'Blue Titanium': '🔵',
                'White Titanium': '⚪',
                'Black Titanium': '⚫',
            }.get(color, '🎨')
            print(f"   {emoji} {color}")
        
        print(f"\n📍 Area di ricerca:")
        print(f"   {location['city_name']}")
        print(f"   (Tutti gli Apple Store nella città)")
        
        print(f"\n⏱️  Intervallo controllo: {self.check_interval} secondi")
        print(f"📢 Notifiche Telegram: {'✅ Attive' if self.notifier else '❌ Disattivate'}")
        print("="*60 + "\n")
    
    async def check_availability(self):
        print(f"\n{'='*60}")
        print(f"🔍 Controllo disponibilità... ({datetime.now().strftime('%H:%M:%S')})")
        print(f"{'='*60}\n")
        
        models = self.config['models']
        location = self.config['location']
        
        # Cerca disponibilità per tutti i modelli
        available = self.apple_checker.get_available_models(
            models, 
            location['postcodes']
        )
        
        print(f"\n{'='*60}")
        
        if available:
            print(f"✅ TROVATI {len(available)} SLOT DISPONIBILI!")
            print(f"{'='*60}\n")
            
            # Raggruppa per store
            stores_dict = {}
            for item in available:
                store_key = item['store']
                if store_key not in stores_dict:
                    stores_dict[store_key] = []
                stores_dict[store_key].append(item)
            
            # Mostra per store
            for store_name, items in stores_dict.items():
                first_item = items[0]
                
                print(f"🏪 {store_name} ({first_item['city']})")
                print(f"   📍 {first_item.get('address', 'N/A')}")
                print(f"   📏 {first_item.get('distance', 'N/A')} km")
                print(f"   📞 {first_item.get('phone', 'N/A')}")
                print(f"   ⏱️  {first_item['pickup_quote']}")
                print(f"\n   📱 Modelli disponibili:")
                
                for item in items:
                    emoji = {
                        'Silver': '🤍',
                        'Cosmic Orange': '🍊',
                        'Natural Titanium': '🟤',
                        'Blue Titanium': '🔵',
                        'White Titanium': '⚪',
                        'Black Titanium': '⚫',
                    }.get(item['color'], '🎨')
                    
                    print(f"      {emoji} {item['color']} - {item['part_number']}")
                
                print()
        else:
            print(f"❌ Nessuna disponibilità al momento")
            print(f"{'='*60}\n")
        
        # Gestione notifiche
        current_keys = {f"{a['model']}_{a['store']}" for a in available}
        new_available = [a for a in available 
                        if f"{a['model']}_{a['store']}" not in self.previous_available]
        
        if new_available:
            print(f"\n🚨🚨🚨 ALERT! 🚨🚨🚨")
            print(f"🎉 {len(new_available)} NUOVE DISPONIBILITÀ!")
            print(f"🚨🚨🚨 ALERT! 🚨🚨🚨\n")
            
            if self.notifier:
                await self.notifier.send_availability_alert(new_available)
                print(f"✅ Notifica Telegram inviata!\n")
            else:
                print(f"⚠️  Notifiche Telegram disattivate\n")
        
        self.previous_available = current_keys
    
    async def run(self):
        if self.notifier:
            await self.notifier.send_startup_message()
        
        print("\n🚀 Bot avviato! Monitoraggio in corso...\n")
        
        iteration = 0
        
        while True:
            try:
                iteration += 1
                print(f"\n🔄 Iterazione #{iteration}")
                
                await self.check_availability()
                
                print(f"⏳ Prossimo controllo tra {self.check_interval} secondi...")
                print(f"   (Premi Ctrl+C per fermare)\n")
                
                await asyncio.sleep(self.check_interval)
                
            except KeyboardInterrupt:
                print("\n\n⛔ Bot fermato dall'utente")
                print("👋 Arrivederci!\n")
                break
            except Exception as e:
                print(f"\n❌ Errore: {e}")
                print(f"⏳ Riprovo tra 60 secondi...\n")
                await asyncio.sleep(60)


if __name__ == "__main__":
    bot = iPhoneBot()
    asyncio.run(bot.run())