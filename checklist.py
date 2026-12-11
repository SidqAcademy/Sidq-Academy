"""Local admission inventory checker. No network or personal data required."""
import argparse
import json
from pathlib import Path

def missing_documents(required, available):
    if not all(isinstance(x, list) and all(isinstance(v, str) and v.strip() for v in x) for x in (required, available)):
        raise ValueError("required and available must be lists of nonempty strings")
    present = {v.strip().casefold() for v in available}
    return list(dict.fromkeys(v.strip() for v in required if v.strip().casefold() not in present))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--lang", choices=["en", "uz"], default="en")
    args = parser.parse_args()
    try:
        data = json.loads(args.inventory.read_text(encoding="utf-8"))
        missing = missing_documents(data["required"], data["available"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Invalid inventory: {exc}\n")
    labels = {"en": ("Missing documents", "All listed documents present"), "uz": ("Yetishmayotgan hujjatlar", "Ro'yxatdagi barcha hujjatlar mavjud")}
    title, complete = labels[args.lang]
    print(title + ":\n" + "\n".join("- " + v for v in missing) if missing else complete)
    return 1 if missing else 0

if __name__ == "__main__":
    raise SystemExit(main())
