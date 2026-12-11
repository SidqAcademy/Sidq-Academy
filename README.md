# SIDQ Open Education Toolkit

Early-stage open-source toolkit for educational organizations in Central Asia. The initial release provides a local, dependency-free checklist validator for university admission document inventories, with Uzbek and English output. It does not determine admission eligibility or process document contents.

## Usage

Requires Python 3.10+. Run `python checklist.py inventory.json --lang uz` or `python checklist.py inventory.json --lang en`. See `example.json` for the input format. Run tests with `python -m unittest discover`.

## Privacy

Use generic document identifiers only. Do not upload passports, student records, credentials or other personal data to GitHub. Requirements must be supplied from the relevant university's official guidance.

## Status

Early-stage toolkit; no verified adoption or download metrics. Includes deterministic workflow planning, tuition filtering and an optional local Ollama adapter. Optional Gemini and OpenRouter adapters are available with explicit cloud opt-in; live calls are unverified. Telegram is not implemented. See [cloud AI guidance](docs/cloud-ai.md) and [prompt examples](prompts/).

See [documentation](docs/index.md). Run `python -m pip install .` to install locally. Live model inference requires a separately installed Ollama server.

## Contributions

Issues and pull requests improving validation, translations and accessibility are welcome. Include tests and avoid personal data.

License: MIT.
