# Repository storage policy

## Active baseline

Kagari R34 is the active starting model. Motion v1.0 adds two clips via a verified binary patch. See the [handoff](KAGARI_CODEX_HANDOFF.md).
The shared runtime parts are not separate candidate exports. Keep authored geometry, materials, rig and clips unchanged for packaging-only changes.

## Historical V2 freeze

Owner decision: freeze Kagari V2 appearance at authored revision `b3cd80182fd6de63c0d5b4b6ffed68992600f3e2` and verified handoff `33ff18048d8cfabbfab3156413f65415c797b81b`. Do not alter Kagari geometry, face, hair, outfit, palette, rig or animations as part of repository cleanup. Preserve all original input assets, licenses, build scripts, validators and the V2 report/evidence. This is not production integration approval.

## Generated output

All `output/` content is local/generated and ignored. Do not force-add it. For the active baseline use F5 as documented in the [Kagari handoff](KAGARI_CODEX_HANDOFF.md). Keep the exact original verified delivery (.blend, GLB, texture archive and checksums) in the existing external delivery/local archive; do not discard it on the assumption that a rebuild is byte-identical. The repo does not track those original binaries.

Historical POC-01, Goal V1 and skeleton test outputs were removed from the active tree, not Git history. All 31 original files (19,389,801 bytes) remain available at [pre-cleanup output archive](https://github.com/rua-den/ash-asset-lab/tree/33ff18048d8cfabbfab3156413f65415c797b81b/output). Historical reports mentioning those paths should be read at that revision when reviewing old evidence. For active V2 evidence use [reconstruction](../reports/KAGARI_V2_RECONSTRUCTION_REPORT.md) and [movement handoff](../reports/KAGARI_V2_MOVEMENT_HANDOFF.md).

Commit only source inputs with documented licenses, reproducible code, concise reports, machine validation JSON and a small curated set of compressed review images under reports/. Keep full-resolution render batches, videos, temporary exports, Blender backups, downloaded archives and engine caches out of Git. Prefer JPEG/WebP review boards where appropriate. Avoid duplicate archives and extracted copies. Before committing new binary sources, verify that the asset is needed and not already in the project.

Owner-approved exception for the Kagari D local preview: track only the byte parts of the single runtime GLB and its manifest under `input/kagari_d_preview/` so the viewer works from the checkout. This does not unignore `output/` or add a Blender file, ZIP, renders, or alternate binaries.

This cleanup does not rewrite history, remove experiment branches, change Git LFS, or change the ASH REQUIEM repository. A smaller checkout does not imply smaller historical clone size.
