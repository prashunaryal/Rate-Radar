import typer
from pathlib import Path
from .models import Item, Assumptions
from .tariffs import load_tariffs
from .calculator import landed_cost
from .io_csv import write_quotes


def main(
    unit_price: float,
    quantity: int,
    hs_code: str,
    description: str = "Item",
    out: str = "data/example_quotes.csv",
):
    base_dir = Path(__file__).resolve().parent.parent
    hs_path = base_dir / "data" / "hs_reference.csv"
    if not hs_path.exists():
        typer.echo(f"Missing HS data file: {hs_path}", err=True)
        raise typer.Exit(code=1)

    tariffs = load_tariffs(str(hs_path))
    if hs_code not in tariffs:
        typer.echo(f"HS code {hs_code} not found in {hs_path}", err=True)
        raise typer.Exit(code=1)

    item = Item(
        hs_code=hs_code,
        description=description,
        unit_price=unit_price,
        quantity=quantity,
    )
    result = landed_cost(item, tariffs[hs_code], Assumptions())

    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_quotes([result], str(out_path))
    typer.echo(f"✅ Saved → {out_path}")


if __name__ == "__main__":
    typer.run(main)


