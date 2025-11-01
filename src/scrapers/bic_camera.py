"""
Scraper Selenium STEALTH per Bic Camera
Usa selenium-stealth per bypassare protezioni anti-bot
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
from typing import List, Dict, Optional
from datetime import datetime

class BicCameraChecker:
    """Controlla disponibilità iPhone su Bic Camera usando Selenium Stealth"""
    
    def __init__(self, headless: bool = True):
        """
        Inizializza il checker
        
        Args:
            headless: Se True, browser invisibile
        """
        self.headless = headless
        self.driver = None
    
    def _init_driver(self):
        """Inizializza il browser Chrome stealth"""
        if self.driver:
            return
        
        print("🚀 Avvio browser Chrome (stealth mode)...")
        
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-notifications')
        chrome_options.add_argument('--disable-popup-blocking')
        
        # Disabilita logging
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_argument('--log-level=3')
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Applica stealth settings
            stealth(self.driver,
                languages=["ja-JP", "ja", "en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
            )
            
            self.driver.implicitly_wait(10)
            
            print("✅ Browser avviato con stealth mode\n")
            
        except Exception as e:
            print(f"❌ Errore nell'avvio: {e}")
            raise
    
    def _close_driver(self):
        """Chiude il browser"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
            self.driver = None
    
    def _wait_for_page_load(self, extra_wait: int = 3):
        """Aspetta caricamento completo"""
        try:
            WebDriverWait(self.driver, 20).until(
                lambda d: d.execute_script('return document.readyState') == 'complete'
            )
            time.sleep(extra_wait)
        except:
            time.sleep(extra_wait)
    
    def check_product_availability(self, product_id: str, save_screenshot: bool = False) -> Dict:
        """
        Controlla disponibilità prodotto
        
        Args:
            product_id: ID prodotto Bic Camera
            save_screenshot: Salva screenshot per debug
        
        Returns:
            Dict con risultati
        """
        self._init_driver()
        
        url = f"https://www.biccamera.com/bc/item/{product_id}/"
        
        print(f"📄 Apertura pagina prodotto...")
        print(f"   URL: {url}\n")
        
        try:
            # Carica pagina
            self.driver.get(url)
            self._wait_for_page_load(5)
            
            if save_screenshot:
                self.driver.save_screenshot(f'bic_debug_{product_id}.png')
                print("📸 Screenshot salvato\n")
            
            # Verifica blocco anti-bot
            page_text = self.driver.page_source
            
            if "通信に問題があるため" in page_text or "アクセスを遮断" in page_text:
                print("🛡️  Rilevato blocco anti-bot, attendo e riprovo...\n")
                
                time.sleep(8)
                self.driver.get(url)
                self._wait_for_page_load(7)
                
                page_text = self.driver.page_source
                
                if "通信に問題があるため" in page_text:
                    print("❌ Ancora bloccato. Bic Camera ha protezioni forti.\n")
                    print("💡 Suggerimento: Prova con headless=False per vedere cosa succede\n")
                    return {
                        'available': False,
                        'error': 'Blocked by anti-bot protection'
                    }
            
            # Verifica prodotto non trovato
            if "お探しのページは見つかりませんでした" in page_text:
                print("❌ Prodotto non trovato\n")
                return {
                    'available': False,
                    'error': 'Product not found'
                }
            
            # Estrai nome prodotto
            try:
                product_name = self.driver.find_element(By.CSS_SELECTOR, 'h1.bcs_title, h1.prod_title, h1').text
                print(f"📱 Prodotto: {product_name}\n")
            except:
                product_name = f"Product {product_id}"
                print(f"📱 Prodotto: {product_name}\n")
            
            # Analizza disponibilità
            print("🔍 Analisi disponibilità...\n")
            
            page_lower = page_text.lower()
            
            # Pattern disponibilità
            available_keywords = [
                '在庫あり',
                '取り置き可能',
                '店舗在庫あり',
                'ご注文いただけます',
                '購入する',
                'カートに入れる',
            ]
            
            unavailable_keywords = [
                '在庫なし',
                '販売終了',
                '取扱い終了',
                '品切れ',
                '入荷待ち',
            ]
            
            # Controlla NON disponibilità
            for keyword in unavailable_keywords:
                if keyword in page_lower:
                    print(f"❌ Trovato: '{keyword}'\n")
                    return {
                        'available': False,
                        'message': f'Out of stock: {keyword}',
                        'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
            
            # Controlla disponibilità
            found = []
            for keyword in available_keywords:
                if keyword in page_lower:
                    found.append(keyword)
            
            if found:
                print(f"✅ Disponibile! Trovati indicatori:")
                for kw in found:
                    print(f"   • {kw}")
                print()
                
                stores = self._extract_store_info()
                
                if stores:
                    return {
                        'available': True,
                        'stores': stores,
                        'total_stores': len(stores),
                        'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                else:
                    return {
                        'available': True,
                        'stores': [{
                            'store_name': 'Bic Camera',
                            'status': 'Disponibile'
                        }],
                        'total_stores': 1,
                        'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
            
            # Cerca pulsanti acquisto
            try:
                buy_buttons = self.driver.find_elements(By.XPATH,
                    "//button[contains(text(), '購入') or contains(text(), 'カート')] | " +
                    "//a[contains(@class, 'btn') and (contains(text(), '購入') or contains(text(), 'カート'))]"
                )
                
                for btn in buy_buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        print("✅ Pulsante acquisto attivo trovato\n")
                        return {
                            'available': True,
                            'stores': [{
                                'store_name': 'Bic Camera Online',
                                'status': 'Acquistabile'
                            }],
                            'total_stores': 1,
                            'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
            except:
                pass
            
            print("❌ Nessun indicatore di disponibilità\n")
            
            return {
                'available': False,
                'message': 'No availability found',
                'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            print(f"❌ Errore: {e}\n")
            
            if save_screenshot:
                try:
                    self.driver.save_screenshot(f'bic_error_{product_id}.png')
                except:
                    pass
            
            return {
                'available': False,
                'error': str(e)
            }
    
    def _extract_store_info(self) -> List[Dict]:
        """Estrae info negozi"""
        stores = []
        
        try:
            store_selectors = [
                '.bcs_shopstock_item',
                '.shop_stock_item',
                'div[class*="shop"][class*="stock"]',
            ]
            
            for selector in store_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements:
                        for elem in elements[:10]:
                            text = elem.text
                            
                            if any(kw in text for kw in ['在庫', '取り置き', '◎', '○']):
                                store_name = "Bic Camera"
                                
                                try:
                                    name_elem = elem.find_element(By.CSS_SELECTOR, 'h3, h4, .name')
                                    store_name = name_elem.text.strip()
                                except:
                                    pass
                                
                                stores.append({
                                    'store_name': store_name,
                                    'status': text[:100]
                                })
                        
                        if stores:
                            break
                except:
                    continue
        except:
            pass
        
        return stores
    
    def get_available_models(self, models: List[Dict]) -> List[Dict]:
        """Cerca disponibilità per più modelli"""
        
        print(f"\n{'='*60}")
        print(f"🏪 BIC CAMERA - Controllo Disponibilità")
        print(f"{'='*60}\n")
        
        available = []
        
        try:
            for i, model in enumerate(models, 1):
                bic_id = model.get('bic_camera_id')
                
                if not bic_id:
                    print(f"⚠️  Nessun ID per: {model.get('name')}\n")
                    continue
                
                model_name = model.get('name', f'Product {bic_id}')
                
                print(f"[{i}/{len(models)}] 📱 {model_name}")
                print(f"{'='*60}")
                
                result = self.check_product_availability(bic_id, save_screenshot=(i==1))
                
                if result.get('available'):
                    stores = result.get('stores', [])
                    
                    print(f"✅ DISPONIBILE ({len(stores)} risultati)\n")
                    
                    for store in stores:
                        available.append({
                            'model': model_name,
                            'color': model.get('color', 'Unknown'),
                            'bic_camera_id': bic_id,
                            'store': store['store_name'],
                            'status': store['status'],
                            'retailer': 'Bic Camera',
                            'checked_at': result.get('checked_at')
                        })
                else:
                    error = result.get('error', result.get('message', 'Unknown'))
                    print(f"❌ Non disponibile ({error})\n")
                
                time.sleep(5)
        
        finally:
            self._close_driver()
        
        return available
    
    def __del__(self):
        self._close_driver()


# Test
if __name__ == "__main__":
    print("="*60)
    print("🏪 BIC CAMERA STEALTH CHECKER - Test")
    print("="*60 + "\n")
    
    checker = BicCameraChecker(headless=True)
    
    test_models = [
        {
            'name': 'iPhone 17 Pro Max 256GB Cosmic Orange',
            'bic_camera_id': '14459246',
            'color': 'Cosmic Orange'
        }
    ]
    
    available = checker.get_available_models(test_models)
    
    print("\n" + "="*60)
    print("📊 RISULTATI")
    print("="*60 + "\n")
    
    if available:
        print(f"✅ Trovati {len(available)} risultati:\n")
        for item in available:
            print(f"📱 {item['model']}")
            print(f"   🏪 {item['store']}")
            print(f"   📊 {item['status']}")
            print()
    else:
        print("❌ Nessuna disponibilità")
        print("\n💡 Se continua ad essere bloccato,")
        print("   Bic Camera è troppo protetto per scraping automatico.\n")
    
    print("="*60)