from .models import Item, Assumptions, Tariff
from .countries import get_country_freight

def landed_cost(item: Item, tariff: Tariff, a: Assumptions, country_code: str = None) -> dict:
    """
    Calculate landed cost for an item.
    
    Args:
        item: Item details
        tariff: Tariff information
        a: Assumptions (freight, insurance rate)
        country_code: Optional country code for country-specific freight
    """
    product_value = item.unit_price * item.quantity
    
    # Use country-specific freight if country_code is provided
    if country_code:
        freight = get_country_freight(country_code, a.freight_flat)
    else:
        freight = a.freight_flat
    
    insurance = (product_value + freight) * a.insurance_rate
    customs_value = product_value + freight + insurance
    duty = customs_value * (tariff.ad_valorem / 100.0)
    total = product_value + freight + insurance + duty
    return {
        "hs_code": item.hs_code,
        "description": item.description,
        "quantity": item.quantity,
        "unit_price": item.unit_price,
        "product_value": round(product_value, 2),
        "freight": round(freight, 2),
        "insurance": round(insurance, 2),
        "customs_value": round(customs_value, 2),
        "duty": round(duty, 2),
        "total_landed_cost": round(total, 2),
        "country_code": country_code or item.origin,
    }

def compare_countries(item: Item, tariff: Tariff, a: Assumptions, country_codes: list[str]) -> list[dict]:
    """
    Compare landed costs across multiple countries.
    
    Returns list of results sorted by total_landed_cost (cheapest first).
    """
    results = []
    for country_code in country_codes:
        result = landed_cost(item, tariff, a, country_code)
        results.append(result)
    
    # Sort by total landed cost (cheapest first)
    results.sort(key=lambda x: x['total_landed_cost'])
    return results