---
card_id: lovable-2026-09-11-6d254c
date: '2026-09-11'
description: 'Lovable · 2026-09-11 · Enterprise and Administration: Workspace admins
  and owners on Business and Enterprise plans can now edit the connection settings
  of an…'
diffusion:
  first_in_tracked: '[[Changes/Notion/2020-01-14-export-members-as-csv-for-enterprise-plans-quickly-download-a-list-of-the-people|Export
    members as CSV (for Enterprise Plans) Quickly download a list of the people…]]'
  inference: No adoption, equivalence, or causation claim.
  lag_days: 2432
  relation: same-theme-chronology
  role: later-observed
  scope: tracked-products-only
  theme: enterprise-admin
  tracked_products_count: 45
evolves_from: []
extractor_version: fallback-v5
impact: incremental
kind: launch
machine_hash: a6f35920863a49fc4b7250b73924f1a1f7384078a8ff7a8c64a7aa6e77bc35d6
product: lovable
product_name: Lovable
record:
  card_id: lovable-2026-09-11-6d254c
  comparison: ''
  date: '2026-09-11'
  description: 'Lovable — Lovable updates — 2026-09-11: Workspace admins and owners
    on Business and Enterprise plans can now edit the connection settings of an existing
    [SSO provider](https://docs.lovable.dev/features/business/sso.md#manage-an-existing-sso-provider).
    Open the provider in your workspace''s identity settings and use its **Connection**
    tab to change the SAML sign-on URL, the signing certificates, or the OIDC client
    secret.'
  evidence:
  - quote: Workspace admins and owners on Business and Enterprise plans can now edit
      the connection settings of an existing [SSO provider](https://docs.lovable.dev/features/business/sso.md#manage-an-existing-sso-provider).
      Open the provider in your workspace's identity settings and use its **Connection**
      tab to change the SAML sign-on URL, the signing certificates, or the OIDC client
      secret.
    source_release: https://docs.lovable.dev/changelog
  - quote: You can now add several signing certificates to a SAML provider. Lovable
      accepts sign-ins signed with any of them, so you can add your identity provider's
      new certificate before it takes effect and remove the old one afterwards.
    source_release: https://docs.lovable.dev/changelog
  - quote: For an OIDC provider, you can now record when the client secret expires,
      and the **Connection** tab shows how long the secret remains valid.
    source_release: https://docs.lovable.dev/changelog
  extractor_version: fallback-v5
  impact: incremental
  kind: launch
  product: lovable
  product_name: Lovable
  slug: edit-an-sso-provider-s-connection-settings
  source_release: lovable-2026-09-11-2026-09-11-fe1ab3d8
  source_type: lovable_changelog
  theme: enterprise-admin
  theme_matches:
  - matched_terms:
    - admins
    - enterprise
    score: 100
    theme: enterprise-admin
  - matched_terms:
    - tab
    score: 50
    theme: editor-experience
  title: Edit an SSO provider's connection settings
  type: change
related_changes:
- '[[Changes/Devin/2026-09-11-safer-secret-defaults|Safer Secret Defaults]]'
- '[[Changes/Devin/2026-09-11-effective-membership-in-member-lists|Effective Membership
  in Member Lists]]'
- '[[Changes/Lovable/2026-09-11-lock-workspace-membership-to-your-identity-provider|Lock
  workspace membership to your identity provider]]'
source_release: '[[Releases/Lovable/lovable-2026-09-11-2026-09-11-fe1ab3d8|lovable-2026-09-11-2026-09-11-fe1ab3d8]]'
source_type: lovable_changelog
theme: enterprise-admin
title: Edit an SSO provider's connection settings
type: change
---

<!-- chronolog:begin region="header" -->
# Edit an SSO provider's connection settings

**Lovable** · 2026-09-11 · [[Themes/enterprise-admin|Enterprise and Administration]] · Launch · [Official source](https://docs.lovable.dev/changelog) · from [[Releases/Lovable/lovable-2026-09-11-2026-09-11-fe1ab3d8|Lovable updates — 2026-09-11]]

Suggested theme · **Unreviewed candidate**. Check the official excerpt before using this classification.
<!-- chronolog:end -->

<!-- chronolog:begin region="evidence" -->
> Workspace admins and owners on Business and Enterprise plans can now edit the connection settings of an existing [SSO provider](https://docs.lovable.dev/features/business/sso.md#manage-an-existing-sso-provider). Open the provider in your workspace's identity settings and use its **Connection** tab to change the SAML sign-on URL, the signing certificates, or the OIDC client secret.
>
> You can now add several signing certificates to a SAML provider. Lovable accepts sign-ins signed with any of them, so you can add your identity provider's new certificate before it takes effect and remove the old one afterwards.
>
> For an OIDC provider, you can now record when the client secret expires, and the **Connection** tab shows how long the secret remains valid.
>
> Source: https://docs.lovable.dev/changelog
<!-- chronolog:end -->

<!-- chronolog:begin region="context" -->
## Also in this release

- [[Changes/Lovable/2026-09-11-get-a-warning-when-another-lovable-project-already-uses-your-supabase-project|Get a warning when another Lovable project already uses your Supabase project]] · Apps and Integrations
- [[Changes/Lovable/2026-09-11-preview-a-remixable-project-without-signing-in|Preview a remixable project without signing in]] · Interface Experience
- [[Changes/Lovable/2026-09-11-require-two-factor-authentication-for-your-workspace|Require two-factor authentication for your workspace]] · Account and Access
- [[Changes/Lovable/2026-09-11-preview-pdf-attachments-in-chat|Preview PDF attachments in chat]] · Context Window
- [[Changes/Lovable/2026-09-11-lock-workspace-membership-to-your-identity-provider|Lock workspace membership to your identity provider]] · Enterprise and Administration
- [[Changes/Lovable/2026-09-11-connect-other-mcp-clients-to-the-lovable-mcp-server|Connect other MCP clients to the Lovable MCP server]] · Account and Access
- [[Changes/Lovable/2026-09-11-clearer-sharing-settings-for-connections|Clearer sharing settings for connections]] · Collaboration
<!-- chronolog:end -->

<!-- chronolog:begin region="nearby" -->
## Nearby in Enterprise and Administration

- Earlier: 2026-09-11 · Devin · [[Changes/Devin/2026-09-11-effective-membership-in-member-lists|Effective Membership in Member Lists]]
- Later: 2026-09-11 · OpenClaw · [[Changes/OpenClaw/2026-09-11-messages-arriving-while-openclaw-is-paused-now-wait-until-it-is-ready-again-and|Messages arriving while OpenClaw is paused now wait until it is ready again…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="relations" -->
## Related

- Earliest classified record in the tracked set (unreviewed): 2020-01-14 · Notion · [[Changes/Notion/2020-01-14-export-members-as-csv-for-enterprise-plans-quickly-download-a-list-of-the-people|Export members as CSV (for Enterprise Plans) Quickly download a list of the people…]]
<!-- chronolog:end -->

<!-- chronolog:begin region="footer" -->
[Report an issue with this card](https://github.com/Wang-Shuo/chronolog/issues/new?title=Card%20feedback%3A%20lovable-2026-09-11-6d254c&body=Card%3A%20Changes%2FLovable%2F2026-09-11-edit-an-sso-provider-s-connection-settings.md%0ACard%20ID%3A%20lovable-2026-09-11-6d254c%0ASource%3A%20https%3A%2F%2Fdocs.lovable.dev%2Fchangelog%0A%0AWhat%20should%20be%20corrected%3F%0A)
<!-- chronolog:end -->