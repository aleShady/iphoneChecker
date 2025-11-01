import os
from telegram import Bot
from telegram.error import TelegramError
from typing import List, Dict

class TelegramNotifier:
    """Gestore notifiche Telegram"""
    
    def __init__(self, token: str, chat_id: str):
        self.bot = Bot(token=token)
        self.chat_id = chat_id
    
    async def send_message(self, message: str):
        """Invia un messaggio semplice"""
        try:
            await self.bot.send_message(chat_id=self.chat_id, text=message, parse_mode='HTML')
            return True
        except TelegramError as e:
            print(f"❌ Errore Telegram: {e}")
            return False
    
    async def send_availability_alert(self, available_models: List[Dict]):
        """Invia alert formattato per modelli disponibili"""
        if not available_models:
            return
        
        message = "🚨 <b>IPHONE DISPONIBILI!</b> 🚨\n\n"
        
        for item in available_models:
            message += f"📱 <b>{item['model']}</b>\n"
            message += f"📍 {item['store']} ({item['city']})\n"
            message += f"⏱️ {item['pickup_quote']}\n"
            message += f"🔗 Part: {item['part_number']}\n\n"
        
        message += f"🕐 Controllato: {available_models[0].get('checked_at', 'N/A')}"
        
        await self.send_message(message)
    
    async def send_startup_message(self):
        """Messaggio di avvio bot"""
        message = "✅ <b>Bot Avviato!</b>\n\n📡 Monitoraggio iPhone attivo..."
        await self.send_message(message)