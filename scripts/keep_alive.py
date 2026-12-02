from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.storage import get_storage_mode, ping_database


def main() -> None:
    ok = ping_database()
    mode = get_storage_mode()
    if not ok:
        print(f"KEEP_ALIVE_FAILED (mode={mode})", file=sys.stderr)
        sys.exit(1)
    print(f"KEEP_ALIVE_OK (mode={mode})")


if __name__ == "__main__":
    main()
