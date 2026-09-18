from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
DBT_DIR = ROOT / "dbt"
PROFILE_DIR = DBT_DIR


def main() -> None:
    load_dotenv(ROOT / ".env", override=False)
    if not os.getenv("SNOWFLAKE_PASSWORD"):
        raise SystemExit("SNOWFLAKE_PASSWORD is missing from .env")

    command = sys.argv[1:] or ["debug"]
    cmd = ["dbt", *command, "--project-dir", str(DBT_DIR), "--profiles-dir", str(PROFILE_DIR)]
    print("Running:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
