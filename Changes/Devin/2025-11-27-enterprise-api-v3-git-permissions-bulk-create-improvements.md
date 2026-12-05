---
card_id: devin-2025-11-27-9db081
date: '2025-11-27'
description: 'Devin · 2025-11-27 · Safety and Privacy: The Enterprise API v3 Git Permissions
  bulk create endpoint now accepts up to 200 permissions per request, increased…'
diffusion:
  first_in_tracked: '[[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke
    Application Access]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 1948
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: safety-privacy
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: launch
machine_hash: dc6e1ab9ba6d86329d65e51f3a57338d29116b3de0e32fda1c33b73e6c218126
product: devin
product_name: Devin
record:
  card_id: devin-2025-11-27-9db081
  comparison: ''
  date: '2025-11-27'
  description: 'Devin — Devin updates — 2025-11-27: The Enterprise API v3 Git Permissions
    bulk create endpoint now accepts up to 200 permissions per request, increased
    from the previous limit of 100. Additionally, the endpoint now validates requests
    to prevent common configuration errors:'
  evidence:
  - quote: 'The Enterprise API v3 Git Permissions bulk create endpoint now accepts
      up to 200 permissions per request, increased from the previous limit of 100.
      Additionally, the endpoint now validates requests to prevent common configuration
      errors:'
    source_release: https://docs.devin.ai/release-notes/2025
  - quote: '**Duplicate detection**: Requests containing identical permissions (same
      connection, repository path, and group prefix) are now rejected with a clear
      error message listing the duplicates.'
    source_release: https://docs.devin.ai/release-notes/2025
  - quote: '**Overlap detection**: Requests containing a repository-specific permission
      that conflicts with a group prefix permission are now rejected. For example,
      adding both `group_prefix: "myorg"` and `repo_path: "myorg/repo1"` for the same
      connection will fail, since the group prefix already covers that repository.'
    source_release: https://docs.devin.ai/release-notes/2025
  - quote: These validations help maintain a clean and unambiguous permission model,
      preventing confusion about which permissions are active and avoiding unexpected
      behavior when managing permissions.
    source_release: https://docs.devin.ai/release-notes/2025
  extractor_version: fallback-v5
  impact: incremental
  kind: launch
  product: devin
  product_name: Devin
  slug: enterprise-api-v3-git-permissions-bulk-create-improvements
  source_release: devin-2025-11-27-2025-11-27-698fd842
  source_type: devin_changelog
  theme: safety-privacy
  theme_resolution: semantic-boundary-review-v1
  title: Enterprise API v3 Git Permissions Bulk Create Improvements
  type: change
related_changes:
- '[[Changes/Lovable/2025-11-26-improved-share-invite-experience|Improved share &
  invite experience]]'
- '[[Changes/Lovable/2025-11-26-private-projects-for-everyone|Private projects for
  everyone]]'
- '[[Changes/Cline/2025-11-27-maint-npm-audit-fix-for-glob-package-vulnerability-by-canvrno-in-https-github-co|maint:
  npm audit fix for glob package vulnerability]]'
source_release: '[[Releases/Devin/devin-2025-11-27-2025-11-27-698fd842|devin-2025-11-27-2025-11-27-698fd842]]'
source_type: devin_changelog
theme: safety-privacy
title: Enterprise API v3 Git Permissions Bulk Create Improvements
type: change
---

<!-- chronolog:begin region="header" -->
# Enterprise API v3 Git Permissions Bulk Create Improvements

**Devin** · 2025-11-27 · [[Themes/safety-privacy|Safety and Privacy]] · Launch · [Official source](https://docs.devin.ai/release-notes/2025) · from [[Releases/Devin/devin-2025-11-27-2025-11-27-698fd842|Devin updates — 2025-11-27]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> The Enterprise API v3 Git Permissions bulk create endpoint now accepts up to 200 permissions per request, increased from the previous limit of 100. Additionally, the endpoint now validates requests to prevent common configuration errors:
>
> **Duplicate detection**: Requests containing identical permissions (same connection, repository path, and group prefix) are now rejected with a clear error message listing the duplicates.
>
> **Overlap detection**: Requests containing a repository-specific permission that conflicts with a group prefix permission are now rejected. For example, adding both `group_prefix: "myorg"` and `repo_path: "myorg/repo1"` for the same connection will fail, since the group prefix already covers that repository.
>
> These validations help maintain a clean and unambiguous permission model, preventing confusion about which permissions are active and avoiding unexpected behavior when managing permissions.
>
> Source: https://docs.devin.ai/release-notes/2025
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->

<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Safety and Privacy

- Earlier: 2025-11-27 · Cline · [[Changes/Cline/2025-11-27-maint-npm-audit-fix-for-glob-package-vulnerability-by-canvrno-in-https-github-co|maint: npm audit fix for glob package vulnerability]]
- Later: 2025-12-02 · Codex CLI · [[Changes/Codex CLI/2025-12-02-9-safety-and-privacy-changes-in-rust-v0-64-0|9 Safety and Privacy changes in rust-v0.64.0]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-07-28 · Descript · [[Changes/Descript/2020-07-28-in-the-case-of-your-account-security-being-compromised-revoke-access-to-your-acc|Revoke Application Access]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20devin-2025-11-27-9db081&body=Card%3A%20Changes%2FDevin%2F2025-11-27-enterprise-api-v3-git-permissions-bulk-create-improvements.md%0ACard%20ID%3A%20devin-2025-11-27-9db081%0ASource%3A%20https%3A%2F%2Fdocs.devin.ai%2Frelease-notes%2F2025%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->