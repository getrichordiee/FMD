from __future__ import annotations

import argparse

from app.core.database import SessionLocal
from app.core.config import settings
from app.services.warranty import sync_warranty_for_all_devices


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync warranty status for all devices into stg_warranty.")
    parser.add_argument("--base-url", type=str, default=settings.warranty_api_base_url, help="Warranty API base URL")
    args = parser.parse_args()

    with SessionLocal() as db:
        result = sync_warranty_for_all_devices(db=db, base_url=args.base_url)

    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
