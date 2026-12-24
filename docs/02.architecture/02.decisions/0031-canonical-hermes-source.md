---
title: "Keep the canonical Hermes source here"
version: "1.1.0"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "System Architect"
updated: "2026-12-24"
layer: "architecture"
artifact_id: "ADR-0031"
scope: {"subject": "hermes-producer-plugin", "layer": "product"}
---

# Keep the canonical Hermes source here

## 내용 계약

### 본문과 규칙

#### Context

##### Problem and Drivers

The Hermes code has two canonical places. `hy-home.docker` (A) owns the shared modules, the Attester and the research prompt, and this repository owns the packaging and its own `tools.py`. On 2026-12-23 a comparison of the 114 files of the A workload found 15 identical here, 11 different and 88 only in A. The prompt here was one change behind, and the Windows tests here were ahead of A.

- One copy of each file must be authoritative, with no pin to keep in step.
- The plugin and the Attester share five modules that fetch a source and store evidence. They must not drift apart.
- The Attester signs reports, so its source and its release must be traceable to one tag.
- The submission contract and the signature must not change.

##### Decision Scope

Which repository holds the source of the plugin, the shared modules, the Attester and the unused Publisher. The decision covers source and releases. It does not cover the operation of the Attester, its key, the Gateway, the Receiver or the Vault.

#### Options

##### Considered Options

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep the pin from A | No migration | The bundle cannot be built from its own repository, and each shared change needs a commit, a pin and a tag in turn | Rejected: it produced the drift |
| Move only the plugin files | A keeps the Attester beside its units | A must pin the five shared modules back from here | Rejected: it turns the pin around |
| Move the plugin, the shared modules, the Attester and the Publisher here | One copy, one test suite and one tag | This repository gains a signing program and a Linux component | Chosen |
| Create a third repository for the Attester | A separate access boundary | The shared modules need a third place, for one maintainer | Rejected: more to keep in step |

##### Trade-offs

The two components now share one release tag, so a change to the Attester alone also produces a tag. In return, a change to a shared module is tested against both consumers in one pull request.

#### Decision

##### Chosen Option

This repository becomes the canonical source of the plugin, the shared modules, the Attester and the Publisher.

- The plugin and the Attester stay separate components. The plugin bundle contains no Attester code, and the plugin keeps its ingest-only authority.
- The Publisher arrives unchanged, because the Attester starts through its entry point. A later change removes it.
- No operational key, token, account or real report enters this repository. The published synthetic test vector of `attestation/2`, with its synthetic seed, is a fixture and may enter.
- The Attester, the Publisher and the research prompt are licensed under MIT, as the plugin files and the eight shared modules already are. The candidate validator and the contract fixtures that move with them get the same mark.

##### Authority and Effect

The user decided this on 2026-12-23 as the owner of both repositories. The matching decision in A is [PROD-ADR-0026](https://github.com/buenhyden/hy-home.docker/blob/8de84e1/docs/02.architecture/02.decisions/0026-hermes-source-home.md). The user accepted this record on the same day, with the approval of [REQ-0002](../../01.requirements/0002-producer-local-adoption.md), which adopts it.

The handover is one moment for all files: the merge of the change that brings them, WU3 of [SPEC-0079](../../03.specs/0079-hermes-source-move/spec.md). Before it, a pin in `source-lock.json` and the proposal ADR-0030 stated who owned each file. After it this repository is canonical, and the files that remain in A are a frozen copy for rollback: a fix is applied in both places and recorded, until A removes them. This record approves no tag, release, installation or removal in A.

#### Consequences

##### Impacts

- The build reads its shared modules from this repository. `source-lock.json` lists the bytes of the 20 bundle members and names no other source.
- The hosted checks must run the Attester tests on Linux beside the Windows tests.
- [Versioning](../../00.workspace/03.process/0009-versioning.md) section 6 changes with the handover: this repository judges the product version, and a release that changes only the Attester raises it too.
- The Attester brings its first third-party dependencies, `cryptography`, `cffi` and `pycparser`. They stay out of the plugin build and its tests, and their adoption needs approval.
- A release of this repository becomes code that A installs as root. A must pin the commit and the archive hash, and must not follow a tag name alone.

##### Follow-up

**End of use, 2026-12-24.** The research collection ended and the Attester was stopped, so no scheduled job or service uses this repository any more. The last release is `v0.5.0`. This decision still states where the source is: this repository keeps the code, the history, the releases and the tags. No new release is planned. If signed collection is needed again, work continues from the `v0.5.0` tag.

ADR-0030, "Pin shared inputs instead of forking", was never accepted. It was rejected on 2026-12-23, because the pin it proposed produced the drift, and it left this folder with the handover. Git history keeps it. Reconsider this decision when the two components no longer share a module, when another person needs access to only one of them, or when the hosted checks can no longer cover both systems.

## 관계와 출처

### 관련 문서

| Relation | Target | Purpose |
| --- | --- | --- |
| requires | [Research Producer ingest boundary](../01.descriptions/0001-producer-ingest-boundary.md) | Owns the component and role boundaries. |
