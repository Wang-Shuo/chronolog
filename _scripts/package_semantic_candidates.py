#!/usr/bin/env python3
"""Package a complete frozen inference run for an explicit offline replay.

This does not run a model, grant review status, or publish the bundle. Keep
development bundles in disposable vaults; the main archive must use a classifier
that has passed its declared quality evaluation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_candidates import bundle_from_run
from _scripts.semantic_model import write_new_json


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--predictions', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error('refusing to overwrite a candidate bundle; use a new output path')
    manifest_path = args.predictions.with_suffix('.manifest.json')
    manifest = json.loads(manifest_path.read_text())
    batches = [json.loads(line) for line in args.predictions.read_text().splitlines() if line.strip()]
    completion_path = args.predictions.with_suffix('.completion.json')
    completion = json.loads(completion_path.read_text()) if manifest.get('completion_contract') else None
    themes = load_theme_vocabulary(args.root / '_scripts/themes.yaml')
    bundle = bundle_from_run(manifest, batches, args.root, themes, completion=completion)
    bundle['artifact_sha256'] = {
        'manifest': hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'predictions': hashlib.sha256(args.predictions.read_bytes()).hexdigest(),
    }
    if completion is not None:
        bundle['artifact_sha256']['completion'] = hashlib.sha256(completion_path.read_bytes()).hexdigest()
    write_new_json(args.output, bundle)
    print(json.dumps({'packaged': len(bundle['predictions']), 'output': str(args.output),
                      'status': 'automated candidates; not editorial review or publication'}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
