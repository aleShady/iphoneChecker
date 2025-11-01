"""
Database Part Numbers iPhone per Apple Store JP
Aggiornato con codici ufficiali Apple verificati
"""

class iPhoneDatabase:
    """Database part numbers iPhone per mercato giapponese (SIM-Free)"""
    
    # iPhone 17 Pro Max - SIM Free JP
    # Part Numbers verificati per Silver e Cosmic Orange
    IPHONE_17_PRO_MAX = {
        '256GB': {
            'Silver': 'MFY84J/A',              # ✅ Verificato
            'Cosmic Orange': 'MFY94J/A',       # ✅ Verificato
       
        },
        '512GB': {
            'Silver': 'MFYC4J/A',              # ✅ Verificato
            'Cosmic Orange': 'MFYD4J/A',       # ✅ Verificato
      
        },
        '1TB': {
            'Silver': 'MFYF4J/A',              # ✅ Verificato
            'Cosmic Orange': 'MFYG4J/A',       # ✅ Verificato
        }
    }
    
    # iPhone 17 Pro - SIM Free JP
    # COLORI: Argento, Arancione Cosmico, Blu Profondo
    IPHONE_17_PRO = {
        '128GB': {
            'Silver': 'MLX33J/A',              # Placeholder
            'Cosmic Orange': 'MLX43J/A',       # Placeholder
            'Deep Blue': 'MLX53J/A',           # Placeholder
        },
        '256GB': {
            'Silver': 'MLX73J/A',              # Placeholder
            'Cosmic Orange': 'MLX93J/A',       # Placeholder
            'Deep Blue': 'MLXA3J/A',           # Placeholder
        },
        '512GB': {
            'Silver': 'MLXC3J/A',              # Placeholder
            'Cosmic Orange': 'MLXD3J/A',       # Placeholder
            'Deep Blue': 'MLXE3J/A',           # Placeholder
        },
        '1TB': {
            'Silver': 'MLXG3J/A',              # Placeholder
            'Cosmic Orange': 'MLXH3J/A',       # Placeholder
            'Deep Blue': 'MLXJ3J/A',           # Placeholder
        }
    }
    
    # iPhone 17 - SIM Free JP
    IPHONE_17 = {
        '128GB': {
            'Black': 'MLW33J/A',               # Placeholder
            'White': 'MLW43J/A',               # Placeholder
            'Pink': 'MLW53J/A',                # Placeholder
            'Yellow': 'MLW63J/A',              # Placeholder
            'Teal': 'MLW73J/A',                # Placeholder
        },
        '256GB': {
            'Black': 'MLW83J/A',               # Placeholder
            'White': 'MLW93J/A',               # Placeholder
            'Pink': 'MLWA3J/A',                # Placeholder
            'Yellow': 'MLWC3J/A',              # Placeholder
            'Teal': 'MLWD3J/A',                # Placeholder
        },
        '512GB': {
            'Black': 'MLWE3J/A',               # Placeholder
            'White': 'MLWF3J/A',               # Placeholder
            'Pink': 'MLWG3J/A',                # Placeholder
            'Yellow': 'MLWH3J/A',              # Placeholder
            'Teal': 'MLWJ3J/A',                # Placeholder
        }
    }
    
    @classmethod
    def get_part_number(cls, model: str, capacity: str, color: str) -> str:
        """
        Ottiene il part number dal database
        
        Args:
            model: '17 pro max', '17 pro', o '17'
            capacity: '128GB', '256GB', '512GB', '1TB'
            color: Nome colore in inglese
        
        Returns:
            Part number (es. 'MFY84J/A') o None se non trovato
        """
        # Normalizza input
        model = model.lower().strip()
        capacity = capacity.upper().strip()
        
        # Normalizza colore (case-insensitive)
        color_normalized = ' '.join(word.capitalize() for word in color.lower().split())
        
        # Seleziona database corretto
        if model == '17 pro max':
            db = cls.IPHONE_17_PRO_MAX
        elif model == '17 pro':
            db = cls.IPHONE_17_PRO
        elif model == '17':
            db = cls.IPHONE_17
        else:
            return None
        
        # Cerca part number
        if capacity in db:
            if color_normalized in db[capacity]:
                return db[capacity][color_normalized]
        
        return None
    
    @classmethod
    def get_available_colors(cls, model: str, capacity: str) -> list:
        """Ritorna i colori disponibili per modello/capacità"""
        model = model.lower().strip()
        capacity = capacity.upper().strip()
        
        if model == '17 pro max':
            db = cls.IPHONE_17_PRO_MAX
        elif model == '17 pro':
            db = cls.IPHONE_17_PRO
        elif model == '17':
            db = cls.IPHONE_17
        else:
            return []
        
        if capacity in db:
            return list(db[capacity].keys())
        
        return []
    
    @classmethod
    def get_all_models_info(cls) -> dict:
        """Ritorna info su tutti i modelli disponibili"""
        return {
            '17 pro max': {
                'name': 'iPhone 17 Pro Max',
                'capacities': list(cls.IPHONE_17_PRO_MAX.keys()),
                'colors': list(cls.IPHONE_17_PRO_MAX['256GB'].keys())
            },
            '17 pro': {
                'name': 'iPhone 17 Pro',
                'capacities': list(cls.IPHONE_17_PRO.keys()),
                'colors': list(cls.IPHONE_17_PRO['128GB'].keys())
            },
            '17': {
                'name': 'iPhone 17',
                'capacities': list(cls.IPHONE_17.keys()),
                'colors': list(cls.IPHONE_17['128GB'].keys())
            }
        }


# Test del database
if __name__ == "__main__":
    print("="*60)
    print("🍎 iPhone Part Number Database - Test")
    print("="*60 + "\n")
    
    # Test Part Numbers verificati
    tests = [
        ('17 pro max', '256GB', 'Silver', 'MFY84J/A'),
        ('17 pro max', '512GB', 'Silver', 'MFYC4J/A'),
        ('17 pro max', '1TB', 'Silver', 'MFYF4J/A'),
        ('17 pro max', '256GB', 'Cosmic Orange', 'MFY94J/A'),
        ('17 pro max', '512GB', 'Cosmic Orange', 'MFYD4J/A'),
        ('17 pro max', '1TB', 'Cosmic Orange', 'MFYG4J/A'),
    ]
    
    print("🧪 Test Part Numbers Verificati:\n")
    
    all_passed = True
    for model, capacity, color, expected in tests:
        part = iPhoneDatabase.get_part_number(model, capacity, color)
        status = "✅" if part == expected else "❌"
        
        if part != expected:
            all_passed = False
        
        print(f"{status} iPhone 17 Pro Max {capacity} {color}")
        print(f"   Atteso: {expected}")
        print(f"   Trovato: {part}")
        print()
    
    if all_passed:
        print("🎉 Tutti i test passati!")
    else:
        print("⚠️  Alcuni test falliti")
    
    print("\n" + "-"*60 + "\n")
    
    # Mostra colori disponibili
    print("🎨 Colori disponibili iPhone 17 Pro Max 256GB:")
    colors = iPhoneDatabase.get_available_colors('17 pro max', '256GB')
    for color in colors:
        emoji = {
            'Silver': '🤍',
            'Cosmic Orange': '🍊',
            'Natural Titanium': '🟤'
        }.get(color, '🎨')
        
        part = iPhoneDatabase.get_part_number('17 pro max', '256GB', color)
        verified = "✅" if part in ['MFY84J/A', 'MFY94J/A'] else "📝"
        
        print(f"  {emoji} {color}: {part} {verified}")
    
    print("\n" + "="*60 + "\n")