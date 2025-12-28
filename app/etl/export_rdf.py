from __future__ import annotations

import argparse
import pathlib

from app.core.database import SessionLocal
from app.services.rdf_export import export_all_to_turtle


def main() -> int:
    parser = argparse.ArgumentParser(description="Export ontology + data as Turtle (TTL).")
    parser.add_argument("--out", type=str, default="service_center.ttl", help="Output TTL file")
    args = parser.parse_args()

    out = pathlib.Path(args.out)

    with SessionLocal() as db:
        ttl = export_all_to_turtle(db)

    out.write_text(ttl, encoding="utf-8")
    print(f"Wrote: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
