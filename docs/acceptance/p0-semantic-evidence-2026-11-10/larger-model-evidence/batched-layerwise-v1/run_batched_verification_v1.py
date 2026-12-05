"""Supervise the frozen batching experiment without touching product content."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from _scripts.run_layerwise_classification import supervise
from _scripts.semantic_model import write_new_json

LAB = ROOT/'_pipeline/semantic-lab'
OUT = LAB/'batched-layerwise-v1'
assert not (OUT/'equivalence.json').exists() and not (OUT/'supervisor.json').exists()
status = supervise([sys.executable,str(LAB/'verify_batched_layerwise_v1.py'),
                    '--output',str(OUT/'equivalence.json')],90,660)
write_new_json(OUT/'supervisor.json',status)
print(json.dumps(status),flush=True)
raise SystemExit(status['exit_code'] or (2 if status['watchdog_stop'] else 0))
