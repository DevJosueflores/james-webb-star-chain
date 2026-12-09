# Example

Create a small stand-in file and register it:

```bash
printf 'example observation bytes\n' > /tmp/observation.fits
PYTHONPATH=src python3 -m james_webb_star_chain \
  --ledger examples/ledger.jsonl \
  add /tmp/observation.fits \
  --asset-id jwst-example-001 \
  --instrument NIRCam

PYTHONPATH=src python3 -m james_webb_star_chain \
  --ledger examples/ledger.jsonl verify
```
