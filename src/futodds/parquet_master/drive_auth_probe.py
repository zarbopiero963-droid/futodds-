"""CLI entry point for the read-only, noninteractive Drive auth preflight."""
from futodds.parquet_master.drive_auth import main

if __name__ == "__main__":
    raise SystemExit(main())
