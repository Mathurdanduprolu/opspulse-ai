from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from opspulse_ai.database import DB_PATH, init_db


def main() -> None:
    init_db()
    print(f"Database initialized at {DB_PATH}")


if __name__ == "__main__":
    main()

