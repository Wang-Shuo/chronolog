"""Build and audit the local P0 snapshot without fetching sources or deploying.

Run after the offline refresh exits. Existing passing unit tests are recorded
separately; this checks the final render and publication collections.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from _scripts.operations import command, code_snapshot
from _scripts.publication import audit
from _scripts.transaction import copy_pages, snapshot, vault_lock

OUT=Path(__file__).resolve().parent
SITE=ROOT/'_pipeline/p0-verification-20261111-r11/site'
REPORT=OUT/'build-r11-verification.json'
assert not SITE.exists() and not REPORT.exists(), 'Preserve previous verification artifacts.'
refresh=json.loads((ROOT/'_pipeline/p0-refresh-20261111-r11-layerwise-default/manifest.json').read_text())
assert refresh['status']=='no-change' and refresh['changed_files']==0, 'Refresh must have finished unchanged.'
report={'checks':{},'base_url':'localhost:8766','delivery':'Local preview only; no deployment','refresh_run':refresh['run_id']}
try:
    with vault_lock(ROOT),tempfile.TemporaryDirectory(prefix='chronolog-p0-r11-build-') as temp:
        vault=Path(temp)/'vault'; vault.mkdir()
        before=snapshot(ROOT)
        report['vault_snapshot_sha256']=hashlib.sha256(json.dumps(before,sort_keys=True).encode()).hexdigest()
        report['code_sha256']=code_snapshot(ROOT)
        copy_pages(ROOT,vault)
        assert snapshot(vault)==before
        command(['npm','run','build','--','--directory',str(vault),'--output',str(SITE)],ROOT,OUT,'build-r11',report,dict(os.environ,CHRONOLOG_BASE_URL=report['base_url']))
        publication=audit(vault,SITE,report['base_url'],ROOT)
        (OUT/'publication-r11.json').write_text(json.dumps(publication,ensure_ascii=False,indent=2)+'\n')
        report['checks']['publication']={'status':'passed','report':'publication-r11.json'}
        assert snapshot(ROOT)==before,'Vault changed during build.'
        assert code_snapshot(ROOT)==report['code_sha256'],'Production code changed during build.'
        report['source_snapshot_unchanged']=True
except Exception as exc:
    report['error']=str(exc)
    raise
finally:
    REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks':report['checks'],'source_snapshot_unchanged':report['source_snapshot_unchanged']},ensure_ascii=False))
