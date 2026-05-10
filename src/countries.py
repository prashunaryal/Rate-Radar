"""Country data with freight costs and metadata"""

# Country codes and their freight costs (base freight cost multiplier)
# These represent relative shipping costs from different countries
COUNTRY_DATA = {
    "CN": {"name": "China", "flag": "🇨🇳", "freight_multiplier": 1.0, "base_freight": 1200},
    "VN": {"name": "Vietnam", "flag": "🇻🇳", "freight_multiplier": 1.1, "base_freight": 1320},
    "IN": {"name": "India", "flag": "🇮🇳", "freight_multiplier": 1.2, "base_freight": 1440},
    "TH": {"name": "Thailand", "flag": "🇹🇭", "freight_multiplier": 1.15, "base_freight": 1380},
    "MY": {"name": "Malaysia", "flag": "🇲🇾", "freight_multiplier": 1.1, "base_freight": 1320},
    "ID": {"name": "Indonesia", "flag": "🇮🇩", "freight_multiplier": 1.25, "base_freight": 1500},
    "PH": {"name": "Philippines", "flag": "🇵🇭", "freight_multiplier": 1.2, "base_freight": 1440},
    "KR": {"name": "South Korea", "flag": "🇰🇷", "freight_multiplier": 0.9, "base_freight": 1080},
    "JP": {"name": "Japan", "flag": "🇯🇵", "freight_multiplier": 0.95, "base_freight": 1140},
    "TW": {"name": "Taiwan", "flag": "🇹🇼", "freight_multiplier": 1.0, "base_freight": 1200},
    "MX": {"name": "Mexico", "flag": "🇲🇽", "freight_multiplier": 0.8, "base_freight": 960},
    "BR": {"name": "Brazil", "flag": "🇧🇷", "freight_multiplier": 1.3, "base_freight": 1560},
    "DE": {"name": "Germany", "flag": "🇩🇪", "freight_multiplier": 1.1, "base_freight": 1320},
    "IT": {"name": "Italy", "flag": "🇮🇹", "freight_multiplier": 1.15, "base_freight": 1380},
    "GB": {"name": "United Kingdom", "flag": "🇬🇧", "freight_multiplier": 1.2, "base_freight": 1440},
}

def get_country_freight(country_code: str, base_freight: float) -> float:
    """Get freight cost for a specific country based on base freight"""
    if country_code in COUNTRY_DATA:
        return COUNTRY_DATA[country_code]["base_freight"] * (base_freight / 1200.0)
    # Default to base freight if country not found
    return base_freight

def get_country_name(country_code: str) -> str:
    """Get country name from code"""
    return COUNTRY_DATA.get(country_code, {}).get("name", country_code)

def get_country_flag(country_code: str) -> str:
    """Get country flag emoji from code"""
    return COUNTRY_DATA.get(country_code, {}).get("flag", "🌍")

def get_all_countries() -> list[tuple[str, str, str]]:
    """Get list of all countries as (code, name, flag) tuples"""
    return [(code, data["name"], data["flag"]) for code, data in COUNTRY_DATA.items()]

