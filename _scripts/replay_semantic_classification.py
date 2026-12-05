#!/usr/bin/env python3
"""Save a source-bound production-helper replay before reviewing sample labels."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from _scripts.extract import load_theme_vocabulary
from _scripts.semantic_evaluation import replay_run
from _scripts.semantic_model import write_new_json


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    for name in ('sample', 'releases', 'predictions', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args(argv)
    manifest_path = args.predictions.with_suffix('.manifest.json')
    completion_path = args.predictions.with_suffix('.completion.json')
    manifest = json.loads(manifest_path.read_text())
    for name, path in [('input_file_sha256', args.sample), ('release_file_sha256', args.releases)]:
        if manifest.get(name) != hashlib.sha256(path.read_bytes()).hexdigest():
            parser.error('sample or releases differ from the files frozen before inference')
    sample = json.loads(args.sample.read_text())
    release_data = json.loads(args.releases.read_text())
    releases = release_data['releases'] if isinstance(release_data, dict) else release_data
    batches = [json.loads(line) for line in args.predictions.read_text().splitlines() if line.strip()]
    completion = json.loads(completion_path.read_text()) if completion_path.exists() else None
    try:
        result = replay_run(sample, releases, manifest, batches,
                            load_theme_vocabulary(args.root / '_scripts/themes.yaml'), args.root, completion)
    except (ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    paths = [args.sample, args.releases, args.predictions, manifest_path, completion_path]
    result['artifact_sha256'] = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    write_new_json(args.output, result)
    print(json.dumps({'selected_inputs': result['selected_inputs'], 'exact_output_replay': True,
                      'source_fingerprints_preserved': True, 'editorial_reviews_supplied': 0,
                      'output': str(args.output), 'scope': result['scope']}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
