"""Allow ``python -m clinical_protocol_cli``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
