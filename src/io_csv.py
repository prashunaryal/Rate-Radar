import csv
from pathlib import Path
from typing import Iterable, Union

FIELDS = [
    "HS Code",
    "Description",
    "Quantity",
    "Unit Price (USD)",
    "Product Value (USD)",
    "Freight Cost (USD)",
    "Insurance (USD)",
    "Customs Value (USD)",
    "Import Duty (USD)",
    "Total Landed Cost (USD)"
]

REQUIRED_KEYS = {
    "hs_code",
    "description",
    "quantity",
    "unit_price",
    "product_value",
    "freight",
    "insurance",
    "customs_value",
    "duty",
    "total_landed_cost",
}

def write_quotes(rows: Iterable[dict], path: Union[str, Path]):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            # Minimal validation: ensure required keys exist
            missing = [k for k in REQUIRED_KEYS if k not in row]
            if missing:
                raise ValueError(f"Missing required keys in row: {missing}")

            writer.writerow({
                "HS Code": row.get("hs_code"),
                "Description": row.get("description"),
                "Quantity": row.get("quantity"),
                "Unit Price (USD)": f"${row.get('unit_price'):.2f}",
                "Product Value (USD)": f"${row.get('product_value'):.2f}",
                "Freight Cost (USD)": f"${row.get('freight'):.2f}",
                "Insurance (USD)": f"${row.get('insurance'):.2f}",
                "Customs Value (USD)": f"${row.get('customs_value'):.2f}",
                "Import Duty (USD)": f"${row.get('duty'):.2f}",
                "Total Landed Cost (USD)": f"${row.get('total_landed_cost'):.2f}",
            })
