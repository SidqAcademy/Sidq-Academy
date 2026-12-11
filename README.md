# SIDQ Open Education Toolkit

Early-stage open-source toolkit for educational organizations in Central Asia. The initial release provides a local, dependency-free checklist validator for university admission document inventories, with Uzbek and English output. It does not determine admission eligibility or process document contents.

## Usage

Requires Python 3.10+. Run `python checklist.py inventory.json --lang uz` or `python checklist.py inventory.json --lang en`. See `example.json` for the input format. Run tests with `python -m unittest discover`.

## Privacy

Use generic document identifiers only. Do not upload passports, student records, credentials or other personal data to GitHub. Requirements must be supplied from the relevant university's official guidance.

## Status

Initial prototype; no verified adoption or download metrics. Future work may include local workflow orchestration and optional Telegram integration.

## Contributions

Issues and pull requests improving validation, translations and accessibility are welcome. Include tests and avoid personal data.

License: MIT.
