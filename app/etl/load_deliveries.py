from __future__ import annotations

import argparse
import pathlib
import pandas as pd

from app.core.database import SessionLocal
from app.services.deliveries import stage_deliveries_from_dataframe, process_staged_deliveries


def main() -> int:
    parser = argparse.ArgumentParser(description="Load supplier deliveries CSV into stg_deliveries and update parts stock.")
    parser.add_argument("csv_path", type=str, help="Path to CSV file with deliveries")
    args = parser.parse_args()

    path = pathlib.Path(args.csv_path)
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    df = pd.read_csv(path)
    with SessionLocal() as db:
        staged = stage_deliveries_from_dataframe(db=db, df=df, source_file=str(path.name))
        processed = process_staged_deliveries(db=db)

    print({"staged": staged, "processed": processed})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
