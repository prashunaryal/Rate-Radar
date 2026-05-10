import csv
from pathlib import Path
from typing import Union, Tuple
from .models import Tariff

def load_tariffs(path: Union[str, Path]) -> dict[str, Tariff]:
    tmap = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row.get("hs_code") and row.get("ad_valorem"):  # Skip empty rows
                tmap[row["hs_code"]] = Tariff(
                    hs_code=row["hs_code"],
                    ad_valorem=float(row["ad_valorem"])
                )
    return tmap

def load_tariffs_with_descriptions(path: Union[str, Path]) -> Tuple[dict[str, Tariff], dict[str, str]]:
    """Load tariffs and descriptions from CSV. Returns (tariffs_dict, descriptions_dict)"""
    tmap = {}
    descriptions = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if row.get("hs_code") and row.get("ad_valorem"):  # Skip empty rows
                hs_code = row["hs_code"]
                tmap[hs_code] = Tariff(
                    hs_code=hs_code,
                    ad_valorem=float(row["ad_valorem"])
                )
                if row.get("description"):
                    descriptions[hs_code] = row["description"]
    return tmap, descriptions