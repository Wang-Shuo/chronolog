# ChronoLog

ChronoLog turns official product release histories into an Obsidian/Quartz vault of
Release pages, normalized Change Cards, product timelines, and cross-product themes.

Current implementation status, priorities, and acceptance criteria are tracked in the
[development plan (2026-10-13)](docs/development-plan-2026-10-13.md). Product, UI and
content design recommendations for the reader-facing site are in the
[design review (2026-10-15)](docs/design-review-2026-10-15.md); delivery progress is
summarised in the [progress record (2026-10-17)](docs/progress-2026-10-17.md). The
[project review (2026-10-31)](docs/review-2026-10-31.md) covers product, content, code
and operations together. The latest [product and content review (2026-11-10)](docs/review-2026-11-10/README.md)
sets the current priorities; [P0 implementation and acceptance evidence](docs/acceptance/p0-semantic-evidence-2026-11-10/README.md)
records the local fixes, verified behavior, and the semantic accuracy target that remains unmet.
The pipeline merges historical Markdown with each new batch, validates a staged vault,
and publishes through a recoverable transaction. Content-quality and public-release
acceptance remain separate milestones.

## Setup

Python 3.11+ and a POSIX environment (macOS/Linux) are required; the pipeline uses a
filesystem lock to serialize writes. Install the Python dependencies and run tests:

```bash
python -m pip install -e '.[dev]'
python -m pytest -q
```

## Official sources

- ChatGPT: [ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)
- Claude Code: [anthropics/claude-code releases](https://github.com/anthropics/claude-code/releases)
- Cursor: [Cursor changelog](https://cursor.com/changelog)
- Codex CLI: [openai/codex releases](https://github.com/openai/codex/releases)
- Gemini CLI: [google-gemini/gemini-cli releases](https://github.com/google-gemini/gemini-cli/releases)
- GitHub Copilot CLI: [github/copilot-cli releases](https://github.com/github/copilot-cli/releases)
- Windsurf (now Devin Desktop): [stable desktop changelog](https://docs.devin.ai/desktop/changelog)
- Cline: [cline/cline releases](https://github.com/cline/cline/releases)
- Aider: [Aider-AI/aider releases](https://github.com/Aider-AI/aider/releases)
- OpenHands: [OpenHands/OpenHands releases](https://github.com/OpenHands/OpenHands/releases)
- Claude: [Claude app release notes](https://support.claude.com/en/articles/12138966-release-notes)
- Gemini: [Gemini Apps release notes](https://gemini.google/us/release-notes/?hl=en)
- DeepSeek API: [official API change log](https://api-docs.deepseek.com/updates/)
- ElevenLabs: [official changelog](https://elevenlabs.io/docs/changelog)
- Lovable: [official product changelog](https://docs.lovable.dev/changelog)
- v0: [official product changelog](https://v0.app/changelog)
- Replit: [official weekly updates](https://docs.replit.com/updates)
- Ollama: [ollama/ollama releases](https://github.com/ollama/ollama/releases)
- Dify: [langgenius/dify releases](https://github.com/langgenius/dify/releases)
- Open WebUI: [open-webui/open-webui releases](https://github.com/open-webui/open-webui/releases)
- Suno: [official release notes](https://suno.com/release-notes)
- Runway: [official changelog](https://runway.com/changelog)
- Midjourney: [official updates](https://updates.midjourney.com/)
- Gamma: [official public changelog](https://ideas.gamma.app/changelog)
- Granola: [official update summaries](https://www.granola.ai/updates)
- Google Antigravity: [App and original IDE releases](https://antigravity.google/docs/changelog)
- Manus: [official public updates](https://www.manus.im/updates)
- OpenClaw: [official curated release summaries](https://docs.openclaw.ai/releases)
- OpenCode: [official paginated changelog](https://opencode.ai/changelog)
- Descript: [official public changelog](https://feedback.descript.com/changelog)
- HeyGen: [official public updates](https://heygen.noticeable.news/)
- Synthesia: [official product updates](https://www.synthesia.io/updates)
- Qoder: [unified app changelog](https://changelog.qoder.com/app)
- Kimi Code: [official English changelog](https://github.com/MoonshotAI/kimi-code/blob/main/docs/en/release-notes/changelog.md)
- Microsoft 365 Copilot: [official release notes](https://learn.microsoft.com/en-us/microsoft-365/copilot/release-notes)
- Notion: [official release archive](https://www.notion.com/releases)
- Z.ai API: [official model announcements](https://docs.z.ai/release-notes/new-released)
- Krea: [official changelog](https://www.krea.ai/docs/changelog)
- Recraft: [official public changelog](https://feedback.recraft.ai/changelog)
- Raycast: [official platform changelogs](https://www.raycast.com/changelog)
- Devin: [official annual release archives](https://docs.devin.ai/release-notes/overview)
- LM Studio: [official stable changelog](https://lmstudio.ai/changelog/lmstudio)
- AnythingLLM: [official application releases](https://github.com/Mintplex-Labs/anything-llm/releases)
- Superwhisper: [official platform changelogs](https://superwhisper.com/changelog)
- Wispr Flow: [official What's New archive](https://wisprflow.ai/whats-new)

`_scripts/sources.yaml` is the shared product catalog for collection, public pages,
search, graph and timeline filters. It now tracks 45 products across consumer
assistants, music, image and video generation, presentations, meeting notes,
agents, app building, dictation, local-model tools and developer tools.
GitHub sources use `include_prereleases: false` and `tag_pattern` to exclude preview
builds, separately tagged packages and temporary CI uploads. Larger asset feeds use
smaller API pages to avoid timeouts.

The app collectors preserve explicit publication dates from official HTML and
Markdown. ElevenLabs traverses its full changelog index instead of the 20-entry
Markdown window; Replit traverses dated update URLs in its official sitemap and
verifies each page's heading against that date. Missing pages, malformed dates and
duplicate identities fail the source, so a partial archive cannot be reconciled as
complete. Navigation, hosting widgets and code examples are excluded.

Midjourney traverses its posts sitemap and uses each article's publication date.
Gamma traverses cumulative published-entry pages; Manus follows the public update
cursor and checks the reported total. OpenCode follows every older-updates page.
OpenClaw collects the curated documentation index and dates each version from the
matching stable GitHub release, rather than interpreting its version as a date.
Granola records the dated summaries on its update index. Antigravity covers its
App and original IDE; separately versioned CLI, SDK and editor extensions are excluded.

Descript, Recraft, HeyGen, Synthesia and Notion traverse their public archives;
title-only or summary-only coverage is labeled per source. Notion's explicit
coming-soon blocks are excluded from shipped-change cards. Microsoft 365 Copilot
uses the all-features tab and preserves app scope. Qoder covers its unified app;
Kimi Code and Z.ai API use their dated official notes.

Krea preserves same-day announcements separately. Raycast and Superwhisper retain
platform-qualified versions across all configured platform archives. Devin reads
the annual archives and verifies that they cover every recent overview date;
Desktop remains under the existing Windsurf entry. LM Studio checks its stable
API's pagination and reported total, retaining builds under their version date.
Wispr Flow uses visible publication dates and preserves platform scope.

Coverage limits are carried into each product page and About. Claude and Gemini
app histories are distinct from their coding tools; DeepSeek API represents its API
change log; Replit includes related development-platform changes. Available-endpoint
coverage does not establish a product's launch date or lifetime history. Continue
and Tabby remain disabled.

## Daily incremental updates

The scheduled GitHub workflow runs `python -m _scripts.operations --mode generate`
(see [M3 operations](#m3-operations)): a full collection of every source with
reconciliation, `--allow-partial` so one failed source keeps its archive while the
others update, and every test and build gate in an isolated copy. The local CLI below
is the strict variant for development and replays:

```bash
python _scripts/run_pipeline.py
```

By default each source collects its recent window (up to 30 releases). The pipeline
merges that batch with historical Release and Change records read directly from
Markdown, then rebuilds the full managed product/theme indexes and relations.
Missing items in a recent window are not retired. A successful identical run reports
`no-change`; an HTTP error or unexpected empty source response reports failure and
leaves the vault unchanged.

Dates default to the execution day in `Asia/Shanghai`. Use `--timezone UTC` to change
the clock or `--today YYYY-MM-DD` for a historical replay. Source fetch timestamps
are recorded separately in UTC. Silence analysis uses merged history only for
sources successfully observed in this run.

Run IDs are generated automatically. An explicit `--run-id NAME` must be unused;
retry with a fresh ID to preserve previous diagnostics. `--root /path/to/vault`
selects another vault containing `_scripts` configuration, independently of the
shell's current directory.

## Full historical backfill and reconciliation

```bash
python _scripts/run_pipeline.py \
  --backfill chatgpt,claude-code,cursor \
  --reconcile
```

`--backfill` without a product list selects all enabled sources. `--reconcile`
requires a successful, unlimited full collection for every selected source. Only
that selected scope is reconciled: missing identities are preserved as
`superseded: true`, while unselected sources and pending-review records are protected.
An RSS feed window is not proof of complete history and cannot authorize reconciliation.
“Complete” means the available endpoint was traversed, not proof of lifetime coverage.

Without `--reconcile`, even a full collection only adds or updates identities. Use a
rehearsal copy to inspect the effect of a first migration or intentional retirement
of records before applying it to your working archive.

The ChatGPT Help Center may return a Cloudflare `403`. Save a browser-rendered copy
of the official page outside the new run directory, then supply it explicitly:

```bash
python _scripts/run_pipeline.py \
  --backfill chatgpt,claude-code,cursor \
  --snapshot chatgpt=/absolute/path/chatgpt-release-notes.html \
  --reconcile
```

The pipeline copies this input to the run's `00-snapshots/` directory and records its
hash, original path and file modification time. The modification time is not proof
of when the browser fetched the page; retain that provenance with the original input.
The override affects only ChatGPT; the other selected sources still use live endpoints.
A historical snapshot is not a fresh observation of the upstream site.

## Failure gates, review and recovery

### Offline semantic refresh

```bash
python _scripts/run_pipeline.py --refresh --run-id semantic-refresh-001
```

This reprocesses the durable Markdown archive with current semantic rules and
editorial decisions, validates records and links, and atomically rebuilds affected
pages. It does not fetch sources, advance acquisition timestamps or create new
source-silence observations. Use a fresh run ID each time. Collection, fixtures,
backfill and reconciliation options cannot be combined with `--refresh`.

`_scripts/semantic_reviews.yaml` stores ordinary-card corrections (including
`uncategorized` and `skip`) with rationale, reviewer, review date and a SHA-256 of
the exact original evidence and source identity. Extraction and historical refresh
apply them only while that fingerprint matches. Retired cards keep their original
path and evidence with `superseded: true`; a correction never rewrites a quotation.
These decisions are editorial corrections, not an independent accuracy benchmark.
Theme pages show individually reviewed classifications first and keep automatic
suggestions in a separate, folded **Unreviewed archive candidates** section. Cards
state their classification status. A primary-theme review alone does not authorize
a key moment or a first-availability claim. Displayed review status is rebuilt from
the current registry and expires if the source fingerprint or assigned theme changes.

An optional `_scripts/semantic_candidates.json` supplies offline model candidates
to the same application path for new collections and historical refreshes. No model
bundle is installed by default, and ordinary pipeline runs never load model weights
or contact an inference service. A bundle must bind every prediction to its original
evidence, prepared input, model revision, policy, and input-preparation/vocabulary
version. A stale prediction for a current unreviewed card blocks the transaction;
valid editorial decisions take precedence. Model labels remain unreviewed and cannot
create capability evidence. Non-events retain their original Markdown when retired.

The P0 model experiment ended on 2026-11-11. Its downloaded checkpoints, dedicated
Python environment, caches and temporary experiment scripts have been removed.
Source inputs, predictions, review decisions and experiment code are retained in a
compressed evidence archive. The optional tools below remain available but require
a separately prepared model and environment; ordinary builds need neither. See the
[P0 closeout and cleanup record](docs/acceptance/p0-semantic-evidence-2026-11-10/cleanup-2026-11-11/README.md).
The independent 90% classification accuracy gate remains unmet.

For a local, native Qwen3.5 MLX checkpoint, the optional layerwise runner evaluates
complete inputs while loading one decoder layer at a time. Run it in a Python
environment with `mlx`, `mlx-lm`, `transformers` and the repository dependencies:

```bash
python _scripts/run_layerwise_classification.py \
  --input /path/to/cards.json --releases /path/to/releases.json \
  --model /path/to/native-model --model-name owner/model --model-revision pinned-revision \
  --expected-model-files /path/to/download-completion.json \
  --purpose development --output /path/to/new-predictions.jsonl
```

The optional download manifest must contain `complete: true`, matching `model` and
`revision`, and `files_sha256` for every inference file. All listed files, including
metadata, are verified. The runner does not download weights. It freezes the model
files, source inputs, policy, code and resource limits; rejects truncated evidence
and development-only remapped checkpoints; and keeps each input's cache separate.
`--dry-run` prepares inputs without loading GPU dependencies; use another output
path for the actual run, since previous runs are never overwritten.

Use `--purpose confirmatory` only with a previously frozen independent sample;
digest records in that sample are rejected rather than silently omitted.
`--purpose archive` omits mixed digests and reports their count. Defaults are at
most 128 records and 32,000 suffix tokens per group, a 3 GiB GPU allocation limit,
a 90-second heartbeat deadline and a one-hour total limit. A full archive may need
an explicitly longer `--max-total-seconds`; these bounds are resource controls,
not performance guarantees. The final `.completion.json` is written only after the
supervisor observes the worker's exit. Runs declaring this completion contract
cannot be packaged after a failed, missing or mismatched receipt, even if prediction
rows were already written. Successful execution does not establish theme accuracy.
The scoring tool enforces the same completion check: a failed receipt leaves the
full sample denominator visible but cannot produce `complete` or `threshold_met`.

For the predeclared v3 evaluation, save a read-only replay before label review:

```bash
python _scripts/replay_semantic_classification.py \
  --sample /path/to/frozen-sample.json --releases /path/to/frozen-releases.json \
  --predictions /path/to/predictions.jsonl --output /path/to/new-application.json
```

The sample must include `evaluation_design.protocol_fingerprint` and
`evaluation_design.allocation_fingerprint`, using `semantic_model.fingerprint`
on the parsed protocol and allocation. Each case uses `stratum: earlier` or
`stratum: later`. After reviewing labels, bind their `evaluation_evidence` to
`sample_fingerprint` and `application_fingerprint` with the same canonical JSON
fingerprint function. These are content bindings; they do not prove blind review
or review chronology. Keep the independent review record separately.

```bash
python _scripts/score_semantic_classification.py \
  --sample /path/to/frozen-sample.json --labels /path/to/labels.json \
  --predictions /path/to/predictions.jsonl --output /path/to/new-score.json \
  --evaluation-protocol /path/to/frozen-protocol.json \
  --allocation /path/to/allocation.json --population /path/to/original-cards.json \
  --exclusions /path/to/exclusion-ids.json --releases /path/to/frozen-releases.json \
  --application /path/to/new-application.json
```

Supply all six design options together. V3 retains all 180 records, verifies the
45-product/90-stratum quotas against the original population and exclusions, and
requires both `correct / 180 >= 0.90` and the mean of all 90 stratum accuracies
to reach 0.90. A retired prediction remains in both denominators. The saved replay
must still match the current production helper, inputs and successful completion
receipt; missing evidence prevents a pass. Design-bound samples cannot use the
legacy scoring path. Output files cannot replace existing evidence.

These tools do not select records, freeze a classifier, establish independent
human approval, or publish candidates. The current design still prohibits new
sample selection until those prerequisites are met; see the
[P0 acceptance record](docs/acceptance/p0-semantic-evidence-2026-11-10/README.md).

Package a complete inference run only after its manifest has frozen the current
`classification_contract_sha256`. Use a new output path, then rehearse in an isolated
vault with the explicit `--semantic-candidates /path/to/bundle.json` option:

```bash
python _scripts/package_semantic_candidates.py \
  --predictions /path/to/predictions.jsonl --output /path/to/bundle.json
python _scripts/run_pipeline.py --root /path/to/disposable-vault \
  --refresh --run-id model-replay-001 --semantic-candidates /path/to/bundle.json
```

Packaging is not a quality approval. Development output must stay in isolated
vaults; install a bundle in the main archive only after the classifier's declared
quality evaluation. Keep that installed bundle with the archive configuration for
later runs. The run manifest reports applied, retired, overridden, uncovered and
unused predictions. Ordinary cards absent from a bundle retain existing rule-based
handling and are reported as uncovered, not as model successes. Candidate coverage
and independent accuracy must therefore be reported separately. Evidence-only
digests stay under their existing rules.

`_scripts/capability_reviews.yaml` separately defines research-comparison evidence.
Each selected node requires a capability description, announcement date, official
excerpt and URL, coverage scope, named reviewer/date and evidence fingerprint.
Its active card and archived release must agree on product, source and date. Stale
or missing reviews generate warnings and are excluded, without automatic fallback.
The earliest selected review is not a product launch date. Automatic earliest
theme matches remain in a separately labeled, unreviewed archive index.

### Publication gates

Any requested source failure (unless `--allow-partial` is given, as in the daily
workflow), invalid extracted card (Round 1 DLQ), machine-region conflict, broken link
or failed publication-set check blocks publication. Pending theme candidates are
normal review work, not validation failures.

Theme classification is local and reproducible. `_scripts/themes.yaml` defines the
vocabulary; its `context_aliases` (plan, platform and audience names such as Team,
Enterprise or iOS) decide a theme only when nothing else in the line matches.
`_scripts/backfill_review.yaml` records stable-ID decisions. The pipeline
does not call an external LLM API. Pending records persist as draft Markdown under
`_review/`, excluded from Quartz. Successful re-extraction after a vocabulary or
review-decision update promotes them; resolved review records and notes remain under
`_review/resolved/`. Published facts also persist in machine-owned `record` frontmatter,
so deleting completed run JSON does not remove historical inputs. Human regions,
custom frontmatter and `human_overrides` remain preserved; `human_overrides` is not
yet applied to titles or themes (review 2026-10-31, item 8), so correct a card's theme
with an evidence-bound decision in `_scripts/semantic_reviews.yaml` for an archived
card, or `_scripts/backfill_review.yaml` for the existing extraction review queue.

Inspect `_pipeline/<run-id>/` for:

- `manifest.json`: source status, scope/completeness, evaluation date, phase, outcome,
  semantic changes and editorial warnings.
- `01-collected/` and `02-extracted/`: the current batch and theme candidates.
- `03-merged/`: reconstructed historical inputs plus the new batch.
- `03a-analyzed-per/`, `03b-analyzed-cross/`, `03c-silence/`: merged analyses.
- `04-validated/`: full-vault link checks and any writer conflicts.
- `stage/`: unpublished or successfully verified staging output.

Invalid extracted cards are retained at `_pipeline/dlq/<run-id>-failed.json`.
On failure, fix the source/input or restore the intended machine-owned region and
rerun with a new run ID. Put editorial changes outside machine regions or in
`human_overrides` rather than removing `machine_hash` to bypass a conflict.

Publication journals `_pipeline/transaction.json` and its backup before replacing
files. Ordinary exceptions and handled interrupts trigger rollback. After process
termination, the next run recovers the unfinished transaction first. To recover
without collecting new data:

```bash
python _scripts/run_pipeline.py --recover-only
```

A journal already marked committed is cleaned up without reverting its content.
If a file was edited after interruption or a backup is corrupt, recovery stops and
identifies the conflict; preserve the journal and backups, save the conflicting edit,
and resolve it before retrying. Never delete `_pipeline/` while a run or transaction
is active. Keep acceptance evidence elsewhere before deleting completed runs.

Each file replacement is atomic; the entire multi-file vault is not a filesystem
snapshot. Run builds after the pipeline exits successfully. A second pipeline is
blocked by the vault lock, and edits detected during preparation prevent publication.

## Isolated fixture development

Fixture data must use a separate, initially empty vault. For example, from the
repository root:

```bash
fixture_root="$(mktemp -d /tmp/chronolog-fixture.XXXXXX)"
mkdir -p "$fixture_root/_scripts" "$fixture_root/tests"
cp _scripts/*.yaml "$fixture_root/_scripts/"
cp -R tests/fixtures "$fixture_root/tests/fixtures"
python _scripts/run_pipeline.py --root "$fixture_root" --fixture \
  --today 2026-06-26 --reconcile
```

The main pipeline rejects a fixture run against an archive containing live releases.
Individual stage scripts are debugging tools; calling `writer.py` directly bypasses
the transactional orchestrator and should only be done in disposable vaults.

## Offline replay and M1 verification

A saved collection from the new collector can be replayed without network access:

```bash
python _scripts/run_pipeline.py --root /absolute/path/to/disposable-vault \
  --collection /absolute/path/to/releases.json --today 2026-08-01
```

The file must include `mode`, per-source status, count, timestamp and completeness.
Old JSON without that metadata is rejected; it cannot silently authorize full
reconciliation. Replay source metadata is an explicit input contract, not an
independent audit of the upstream site's completeness.

For the M1 full → incremental → repeat → failure/recovery rehearsal on the historical
648-release snapshot, use the dedicated verification script. It copies the real
vault, removes prior run JSON between steps, and checks that source files stay unchanged:

```bash
python tests/manual/verify_m1_replay.py \
  --collection _pipeline/full-backfill-2026-08-01/01-collected/releases.json \
  --output /tmp/chronolog-m1-replay
```

The output directory must not exist. This historical input is ignored by Git and must
be supplied separately in another checkout; unit regressions remain fully offline.
Results and reports are saved under the output directory.

## Quartz site

```bash
npm install
npx quartz build
```

Quartz reads the repository-root vault. `content/` is an ignored, disposable artifact
from older builds. `_pipeline/`, `_review/`, `_scripts/`, tests and docs are not published.
The source-catalog filter excludes disabled products, fixture records and superseded
records from HTML, search, explorer and graph. Historical Markdown
remains available locally; there is no public archive route for retired records.

Preview locally:

```bash
npx quartz build --serve
```

## M2 content verification

The 2026-10-13 refresh contains 787 releases from ChatGPT, Claude Code and Cursor.
Source acquisition time and release date are separate on the home and product pages.
ChatGPT uses a dated official browser snapshot; Claude Code Releases starts at
v2.0.73 and is not a complete lifetime history. Since W2 a release yields one card per
feature section and theme digests for long lists, without a per-release cap (About
page, "How cards are made"); pending themes stay in `_review/`.

[Acceptance evidence](docs/acceptance/m2-2026-10-13.md) includes the compressed
source corpus, golden samples, actual publication checks and reproduction commands.
The user accepted the [human review packet](docs/acceptance/m2-review-packet.md) on
2026-10-13. M2 is complete; M3 operations remain pending. This acceptance covers
the fixed samples and three narratives, not every candidate in `_review/`.

Cited narratives live in `_scripts/editorial.yaml`; evidence IDs must exist in the
merged release set before product eras render. `m2_review.yaml` records specific
semantic corrections. Chronology does not automatically create `evolves_from` or
claim that one product adopted another's capability. Theme timelines are navigable
year lists, with two curated research summaries.


## M3 operations

[M3 runbook](docs/m3-operations.md) covers repository setup, the daily review PR,
ChatGPT snapshots, source failure isolation, the pipeline health issue, reviewed-commit
deployment and evidence retention. [Implementation evidence](docs/acceptance/m3-2026-10-13.md)
separates local checks from real daily runs; continuous runs (C1), failure-recovery
drills (C3) and handoff (C5) remain open.

The `Quality` workflow runs tests, golden samples, Vault validation, Quartz and
actual publication/RSS checks on every PR. `Generate review candidate` works in an
isolated copy and updates `codex/chronolog-updates` only after its gates pass.
Generation has read-only repository permissions. A separate publisher uses the
job-scoped `GITHUB_TOKEN` to push content, maintain a bot-authored PR and explicitly
dispatch Quality for its exact head. No bot account or long-lived PAT is required.
Timestamp-only acquisition changes produce a run report without opening a PR;
an existing PR still gets Quality dispatched to recover a previous trigger failure.
`Deploy reviewed site` accepts merged commits whose PR final head received human
approval; direct pushes do not deploy.

Local validation without changing the Vault:

```bash
.venv/bin/python -m _scripts.operations --mode check \
  --run-id local-quality-001 --output _pipeline/local-quality-001
```

Set `CHRONOLOG_BASE_URL=host/path` for the intended deployment. RSS is enabled and
checked against the active search index. The reviewed Pages deployment is live at
https://wang-shuo.github.io/chronolog/; repository permissions and branch protection
are configured, and daily generation uses job-scoped temporary credentials.

The ChatGPT Help Center answers automated requests with HTTP 403. Daily generation no
longer works around that by default: ChatGPT keeps its reviewed archive, is marked
delayed, and is refreshed from a manual browser snapshot (runbook section 3). Setting
the repository variable `CHRONOLOG_BROWSER_FALLBACK=true` re-enables the automatic
headed-Chrome capture. A source that fails keeps its archive while complete healthy
sources continue; all-source failure or a missing historical baseline still blocks
generation. Content changes retain human review.

After each scheduled generation a `notify` job maintains one issue, "ChronoLog
pipeline health": it opens (assigned to the repository owner) or comments while a run
failed, a source's reviewed data is older than its `max_staleness_days` in
`_scripts/sources.yaml`, or the review PR has waited three days, and closes on
recovery. Failed runs and stale sources also turn the run red. Page views are counted
with GoatCounter only when the repository variable `CHRONOLOG_GOATCOUNTER_CODE` is set.
See the [M3 operations runbook](docs/m3-operations.md).
