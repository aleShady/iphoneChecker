"""
Scraper Selenium per Yodobashi (più affidabile del requests)
"""
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium_stealth import stealth
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
from typing import List, Dict, Optional
from datetime import datetime
import re

class YodobashiChecker:
    """Controlla disponibilità iPhone su Yodobashi usando Selenium"""
    
    def __init__(self, headless: bool = True):
        """
        Inizializza il checker
        
        Args:
            headless: Se True, browser invisibile
        """
        self.headless = headless
        self.driver = None
    
    def _init_driver(self):
        """Inizializza il browser Chrome"""
        if self.driver:
            return
        
        print("🚀 Avvio browser Chrome...")
        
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
        
        # Disabilita logging
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        chrome_options.add_argument('--log-level=3')
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Applica stealth
            stealth(self.driver,
                languages=["ja-JP", "ja", "en-US", "en"],
                vendor="Google Inc.",
                platform="Win32",
                webgl_vendor="Intel Inc.",
                renderer="Intel Iris OpenGL Engine",
                fix_hairline=True,
            )
            
            self.driver.implicitly_wait(10)
            
            print("✅ Browser avviato\n")
            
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
    
    def _wait_for_page_load(self):
        """Aspetta caricamento completo"""
        try:
            WebDriverWait(self.driver, 20).until(
                lambda d: d.execute_script('return document.readyState') == 'complete'
            )
            time.sleep(2)
        except:
            time.sleep(3)
    
    def check_product_availability(self, product_id: str, save_screenshot: bool = False) -> Dict:
        """
        Controlla disponibilità prodotto
        
        Args:
            product_id: ID prodotto Yodobashi
            save_screenshot: Salva screenshot per debug
        
        Returns:
            Dict con risultati
        """
        self._init_driver()
        
        url = f"https://www.yodobashi.com/product/{product_id}/"
        
        print(f"📄 Apertura pagina Yodobashi...")
        print(f"   URL: {url}\n")
        
        try:
            # Carica pagina
            self.driver.get(url)
            self._wait_for_page_load()
            
            if save_screenshot:
                self.driver.save_screenshot(f'yodo_debug_{product_id}.png')
                print("📸 Screenshot salvato\n")
            
            page_text = self.driver.page_source
            
            # Verifica blocco
            if "Access Denied" in page_text or "アクセスが拒否" in page_text:
                print("🛡️  Accesso bloccato\n")
                return {
                    'available': False,
                    'error': 'Access blocked'
                }
            
            # Verifica 404
            if "お探しの商品が見つかりません" in page_text or "404" in self.driver.title:
                print("❌ Prodotto non trovato\n")
                return {
                    'available': False,
                    'error': 'Product not found'
                }
            
            # Estrai nome prodotto
            try:
                product_name = self.driver.find_element(By.CSS_SELECTOR, 
                    'h1.productName, h1.js_productName, h1[itemprop="name"], h1').text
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
                '在庫僅少',
                '通常24時間以内に発送',
                'お取り寄せ',
                '予約受付中',
                'カートに入れる',
            ]
            
            unavailable_keywords = [
                '在庫なし',
                '販売休止中',
                '取扱い終了',
                '生産完了',
                'ただいま品切れ中',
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
                
                # Cerca info store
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
                            'store_name': 'Yodobashi.com',
                            'status': found[0]
                        }],
                        'total_stores': 1,
                        'checked_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
            
            # Cerca pulsante carrello attivo
            try:
                cart_buttons = self.driver.find_elements(By.XPATH,
                    "//button[contains(text(), 'カート')] | //a[contains(text(), 'カート')]"
                )
                
                for btn in cart_buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        print("✅ Pulsante carrello attivo\n")
                        return {
                            'available': True,
                            'stores': [{
                                'store_name': 'Yodobashi.com',
                                'status': 'Acquistabile online'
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
                    self.driver.save_screenshot(f'yodo_error_{product_id}.png')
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
                '.shopStock',
                '.storeStock',
                '.shopStockItem',
                'div[class*="shop"][class*="stock"]',
            ]
            
            for selector in store_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if elements:
                        print(f"📍 Trovati {len(elements)} elementi store\n")
                        
                        for elem in elements[:10]:
                            text = elem.text
                            
                            if any(kw in text for kw in ['在庫', 'ヨドバシ', '◎', '○']):
                                store_name = "Yodobashi"
                                
                                try:
                                    name_elem = elem.find_element(By.CSS_SELECTOR, 'h3, h4, .name, .shopName')
                                    store_name = name_elem.text.strip()
                                except:
                                    if 'ヨドバシ' in text:
                                        lines = text.split('\n')
                                        for line in lines:
                                            if 'ヨドバシ' in line:
                                                store_name = line.strip()
                                                break
                                
                                # Status
                                status = "在庫情報あり"
                                if '在庫あり' in text:
                                    status = '在庫あり'
                                elif '在庫僅少' in text:
                                    status = '在庫僅少'
                                elif '◎' in text:
                                    status = '◎ (在庫豊富)'
                                elif '○' in text:
                                    status = '○ (在庫あり)'
                                
                                stores.append({
                                    'store_name': store_name,
                                    'status': status
                                })
                                
                                print(f"✅ {store_name}: {status}")
                        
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
        print(f"🏪 YODOBASHI - Controllo Disponibilità")
        print(f"{'='*60}\n")
        
        available = []
        
        try:
            for i, model in enumerate(models, 1):
                yodo_id = model.get('yodobashi_id')
                
                if not yodo_id:
                    print(f"⚠️  Nessun ID per: {model.get('name')}\n")
                    continue
                
                model_name = model.get('name', f'Product {yodo_id}')
                
                print(f"[{i}/{len(models)}] 📱 {model_name}")
                print(f"{'='*60}")
                
                result = self.check_product_availability(yodo_id, save_screenshot=(i==1))
                
                if result.get('available'):
                    stores = result.get('stores', [])
                    
                    print(f"✅ DISPONIBILE ({len(stores)} risultati)\n")
                    
                    for store in stores:
                        available.append({
                            'model': model_name,
                            'color': model.get('color', 'Unknown'),
                            'yodobashi_id': yodo_id,
                            'store': store['store_name'],
                            'status': store['status'],
                            'retailer': 'Yodobashi',
                            'checked_at': result.get('checked_at')
                        })
                else:
                    error = result.get('error', result.get('message', 'Unknown'))
                    print(f"❌ Non disponibile ({error})\n")
                
                time.sleep(3)
        
        finally:
            self._close_driver()
        
        return available
    
    def __del__(self):
        self._close_driver()


# Test
if __name__ == "__main__":
    print("="*60)
    print("🏪 YODOBASHI SELENIUM CHECKER - Test")
    print("="*60 + "\n")
    
    checker = YodobashiChecker(headless=True)
    
    test_models = [
        {
            'name': 'iPhone 17 Pro Max 256GB',
            'yodobashi_id': '100000001009390904',
            'color': 'Unknown'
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
        print("\n💡 Controlla screenshot 'yodo_debug_*.png' per debug\n")
    
    print("="*60)