# Working on the report archive

- Use the [documentation index](docs/README.md) to find the study data, command reference and manuscript build.
- Run `bash scripts/gate.sh` from the checkout before submitting a change. For release metadata also run `python3 bin/icoop manuscript --check --release`.
- Keep reported quantities tied to the [archived aggregates](docs/study/README.md). Changes to manuscript content or its inputs require the pinned Template build and a refreshed PDF and stamp.
- Keep raw request receipts, model answers, credentials and private run artifacts out of repository changes. The public checks and build use the archived data.
