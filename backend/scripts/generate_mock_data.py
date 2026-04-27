from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from opspulse_ai.database import SessionLocal, init_db
from opspulse_ai.services.mock_data_service import reset_and_seed_demo_data


def main() -> None:
    init_db()
    with SessionLocal() as db:
        counts = reset_and_seed_demo_data(db)

    print("OpsPulse AI demo data generated successfully.")
    for name, value in counts.items():
        print(f"- {name}: {value}")


if __name__ == "__main__":
    main()

