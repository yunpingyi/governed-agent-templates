# FDE Delivery Acceptance

## When to use

Accept an AI application built for a client (agent workbench, inquiry/quotation system, internal automation) before sign-off, demo, or paid deployment. Also use when another agent or vendor delivers a system and its completion claims need independent verification. The rule: a feature exists only after it is run and observed, never because the builder said so.

## Intake: separate the layers

- Split the delivery into showcase layer (intro deck, offline demo, scripts), code layer (source, installer, acceptance package), and data layer (demo data vs real data). Accept each layer separately; a polished showcase proves nothing about the code.
- Verify the package is real: shortcuts (.lnk), index files, and screenshots are not code or backups. Count files, compile/run the entry point, check for hardcoded secrets.
- Record version, date, and what changed since the last accepted version. Superseded versions are voided explicitly.

## Security baseline (fail = no sign-off)

- Passwords hashed with salt (scrypt/bcrypt/argon2), minimum length enforced; session cookie HttpOnly + SameSite, expiry set.
- Default bind is localhost; LAN/public exposure only by explicit configuration. External APIs off by default, enabled explicitly, keys from environment variables only.
- No hardcoded secrets in code, docs, or demo data. Scan before accepting; report presence only, never values.
- Export/handover packages containing internal prices, contacts, or attachments must be encrypted with an operator-entered password that is never stored or logged. Unencrypted export is marked do-not-send.
- Uploads: type allowlist, size cap, header check minimum; state plainly if no antivirus/content inspection exists instead of implying it.

## Permission and money gates (test, do not read)

Run these as live tests with at least two non-admin accounts:

1. Role isolation: salesperson A cannot see B's customers, quotes, or attachments; after reassignment, the old owner's download/view is rejected.
2. Floor-price isolation: internal cost/floor price invisible to sales role and absent from every client-facing document (PDF, export, print view).
3. Approval gates: quotation and PI/order require second-level approval; editing an approved document forces re-approval.
4. Payment gate: shipment/delivery blocked until deposit threshold is met; the block is enforced by the system, not by a reminder.
5. Do-not-contact / opt-out records actually suppress outreach actions.
6. Amount integrity: totals, currency, and rounding checked against hand calculation on synthetic data.

Any privilege leak, data loss, amount error, internal-price leak, opt-out failure, false success message, or failed restore = must not sign off. Report the failing test with reproduction steps.

## End-to-end synthetic run

- Drive one synthetic case through the full chain (intake → breakdown with source citations → quote → approval → client document → order check → deposit → delivery gate) using fictional data only.
- AI-generated breakdowns must cite the source line for each extracted field; uncited fields are flagged, not silently trusted.
- Demo data imports and clears without touching the real database; verify counts before and after.

## Backup and restore proof

- Take a backup, restore it into a fresh directory, and verify permissions, pending tasks, document amounts, attachments, and opt-out records survive.
- Wrong-password and tampered-package cases must fail loudly without producing partial files.
- A backup that has never been restored is not a backup; acceptance requires the restore test.

## Claims discipline

- Marketing claims stay bounded: no promised customer acquisition, closing, or profit; time-saving figures labeled as assumptions with their basis.
- Fictional cases in showcase material are labeled fictional on the page, not in a footnote nobody reads.
- Known limitations ship in the README (no virus scan, single-machine, synthetic-data validation) instead of being discovered by the client.

## Deliverable

Acceptance report with: version accepted, tests run with pass/fail evidence, failing items with reproduction, structural shortcomings ranked, and the single next task that unblocks selling/deployment. State plainly what was not tested (real data, concurrency, public network) so the boundary is explicit.
