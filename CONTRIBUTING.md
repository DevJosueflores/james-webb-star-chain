# Contributing

James Webb Star Chain is an independent, community-built preservation project.
Contributions are welcome from astronomers, archivists, blockchain developers,
and open-source builders.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Contribution guidelines

- Keep scientific claims precise and distinguish prototypes from production
  archive infrastructure.
- Do not imply affiliation with NASA, ESA, CSA, or STScI.
- Prefer small, tested pull requests with a clear preservation or provenance
  benefit.
- Document data sources, licenses, and replica locations for sample datasets.
- Never commit credentials, private archive data, or large scientific files.

## Good first areas

- Public JWST metadata ingestion examples
- Replica health checks
- Merkle-root generation and anchoring experiments
- Documentation and verification guides
