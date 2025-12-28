from __future__ import annotations

import argparse
import json
import pathlib

from app.core.database import SessionLocal
from app.services.exporter import export_all_to_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Export database tables to a JSON file.")
    parser.add_argument("--out", type=str, default="export.json", help="Output JSON file")
    args = parser.parse_args()

    out = pathlib.Path(args.out)

    with SessionLocal() as db:
        payload = export_all_to_json(db)

    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(f"Wrote: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
