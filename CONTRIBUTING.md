# Contributing

Fork the repository, create a focused branch, and follow the source setup in README.md. Use a disposable folder with demo data. Run the following before opening a pull request.

    python -m unittest -v
    python -m compileall -q server.py seed.py rules.py

Include the problem, approach, test results and any migration steps. For UI changes check both access levels, drag-and-drop, keyboard access and A4 landscape print preview. Redact screenshots. Keep discussions respectful and specific. Contributions are accepted under the project MIT license.

## Build a release

Use semantic versions. Update the README, changelog, installer metadata and release links together. Run makensis installer.nsi with NSIS 3 from the repository root. Package tracked source only with git archive. Generate SHA-256 checksums and test on a clean Windows machine. Do not include private files, virtual environments or generated credentials.
