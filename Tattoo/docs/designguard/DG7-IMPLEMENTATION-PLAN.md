# DG7.2-A · Implementation plan and approval gates

**Status: proposal only.** Start only on explicit DesignGuard approval. Keep project work in `Tattoo/` on `feature/gallery-admin`. `main`, the designguard branch and `nash-v0.5` are reference points, not implementation targets. No remote state is required to develop or test the core flow.

## Delivery sequence

| Gate | Later work inside `Tattoo/` | Evidence to leave the gate |
|---|---|---|
| 0 · DesignGuard decisions | Confirm the open decisions below. Inventory former serving origins/cache rules, confirm rights and supported phone formats. Approve dependencies and a pinned runtime. | Signed-off scope, budgets and rights record; stop at any unresolved release blocker. |
| 1 · Harness and qualification | Capture the v0.5 reference using an isolated localhost server serving only baseline assets. Prototype bounded image conversion and D1 atomic revision assertion on Linux; use disposable local bindings. | Worst accepted input fits measured resource limits and account plan, clean output, stale write aborts the whole transaction. |
| 2 · Persistence | Apply numbered migrations in order via local Wrangler D1 migrations; enable FK checks and validate indexes, triggers and statement limits. Use the migration ledger; never edit applied migrations. Add admission, receipts, cleanup/reconciliation, audit and paired backup/restore. | Empty install, upgrade from prior local schema, repeat run, injected failure and restore all pass. Use forward fixes; rehearse recovery from a private snapshot, never drop populated tables as rollback. |
| 3 · Worker routes | Implement primary-backed public projection and version-gated reads, Access validation and admin contract in [architecture](DG7-ARCHITECTURE.md). Enforce policy at request dispatch, before static routing. | Passing API, isolation, revocation, upload and race tests; no storage credentials in client or build. |
| 4 · Artist UI | Plain HTML/CSS/JS on the protected host. Single-column list with preview, title/alt, state, slot and usage. Create draft, choose image, show upload progress or busy state, retry failed step, edit or replace. Use explicit publish/unpublish, labelled up/down buttons as a touch/keyboard alternative to drag, ordered feature selector, and a named delete confirmation. | Artist can complete every operation on a phone and keyboard. Preserve inputs on conflict/expiry where safe in memory; distinguish “saved draft” from “published”. |
| 5 · Import and public pages | Dry-run the manifest below against disposable D1/R2; render the approved card markup into the shells before deferred JS runs. Build an allowlisted artifact, never a directory upload. | Compare all titles/positions/slots, list/count and both media renditions. Compare rendered pages to v0.5. Pass the [acceptance matrix](DG7-ACCEPTANCE-CRITERIA.md). |
| 6 · Release review (separate authority) | Provide migration journal, sanitized test results, screenshot diffs, artifact manifest, backup/restore and former-host retirement rehearsal. | DesignGuard and owner sign off before any provisioning, remote writes, workflow enablement or release. No deploy-on-push. |

## Seed manifest

Source is exactly `assets/gallery/work-NN.jpg` at `nash-v0.5`. Use the two-digit NN as a stable unique seed key, position as listed; seed both title and alt from the exact approved alt below. A dash means no slot. Desktop uses all occupied slots; mobile uses the first four.

| NN | Position | Title and alt | Feature slot |
|---|---:|---|---:|
| 01 | 1 | Color ornamental back tattoo | 1 |
| 02 | 2 | Geometric shoulder tattoo | 2 |
| 03 | 3 | Red roses on an arm | 3 |
| 04 | 4 | Blue and black illustrative tattoo | — |
| 05 | 5 | Black-and-grey portrait and skull tattoo | 4 |
| 06 | 6 | Color sleeve tattoo | 5 |
| 07 | 7 | Color ornamental tattoo with floral details | — |
| 08 | 8 | Dark illustrated figure tattoo | — |
| 09 | 9 | Script lettering across the chest | — |
| 10 | 10 | Fine-line memorial design | — |
| 11 | 11 | Blue-grey floral tattoo | — |
| 12 | 12 | Geometric upper arm tattoo | — |
| 13 | 13 | Black-and-grey portrait tattoo | — |
| 14 | 14 | Blue dragon tattoo | — |
| 15 | 15 | Color koi tattoo | — |

1. Extract the approved files and names from the pinned tree, verify path, byte hash, title, position and expected totals before writing. Never enumerate `img/Tattoo/` as seed input; it contains 16 JPEGs. Keep the source-hash/import journal private.
2. In an empty isolated target, create one draft per seed key and pass each source through the same validation, re-encoding, reservation and verify-before-switch path as artist uploads. Record source hash → photo ID → rendition hashes, lengths and dimensions; compare visually to source. Checkpoint every completed pair.
3. On interruption, verify existing records/objects and resume only missing steps, fenced by revision. Abort on mismatched hash, non-seed content or artist edits. A completed migration is a no-op; never reset later artist edits or revive a deleted seed.
4. Once all 15 verify, publish and set initial positions/slots in **one guarded D1 batch**, before public traffic. Check count, all titles and 5/4 featured order. Until validation passes keep target private; discard only failed isolated runs or reclaim their unattached versions. After cutover, rollback to a compatible Worker reading current D1, or a no-store maintenance response. Never restore static galleries as rollback.

## Termux qualification and isolated fallback

Verified on device: Node `v24.22.3`, `process.platform=android`, `process.arch=arm64`, kernel `Linux/aarch64`. Native Chromium and SQLite CLI are on PATH; neither `wrangler` nor `workerd` is. [Wrangler's OS policy](https://developers.cloudflare.com/workers/wrangler/install-and-update/) does not list Android. [Upstream workerd](https://github.com/cloudflare/workerd#running-workerd) lists Linux ARM64 with glibc 2.35+; native Termux uses Android's Bionic libc. ARM instruction set and a recent Node do not establish binary or runtime compatibility. Native Wrangler/workerd is **not a qualified test target**; no install or runtime trial was made. Do not force a Linux package, use unpinned `npx`, or switch to remote bindings to get past this.

- **Phone lane:** localhost-only fixtures, disposable SQLite DB, Node tests with fake bucket/clock/identity verifier inputs and fresh in-memory signing keys. Test contract, transactions, UI states and native Chromium/Playwright (one worker, isolated profile). Point only the test issuer at a local JWKS; never compile a “skip auth” switch into the release build. Mocks cannot certify D1/workerd, actual Access policy or CDN behavior.
- **Linux lane:** after dependency approval, a GitHub Actions `ubuntu-24.04` runner, read-only `contents`, checkout with credentials persistence disabled, working directory `Tattoo`, actions pinned by SHA and Node/dependencies by lockfile. Run local install from lock, then the project-local pinned Wrangler executable. Configure only fake IDs/named local D1 + R2, local migrations with `--local`, local dev with no remote bindings and per-job ephemeral persistence. Bind to loopback. Run real workerd integration, fault injection, HTTP/browser and artifact tests. Destroy only that job's state. Never provide Cloudflare credentials, production IDs, deploy steps, real artist sessions or log JWTs. Prefer synthetic media in exported CI artifacts.
- GitHub discovers workflows **only** from repository-root `.github/workflows/`, outside the authorized `Tattoo/` subtree. Supply a test entry point under `Tattoo/` in a later approved phase; an owner-managed root workflow may invoke it, or request separate scope approval. A standalone supported Linux runner can execute the same entry point until then. No workflow created/triggered here.
- Access redirects/MFA, actual edge routing/cache bypass, managed transform behavior (if selected) and bucket public switches require separately authorized isolated staging evidence. Local emulation is not that evidence. Require separate bindings, bucket, Access audience, test identity and hostname, never shared with production.

## Artifact and licensing gate

Build from an empty output directory using a **positive file manifest**. Ship only the generated page shells through the Worker, `styles.css`, `fonts.css`, `script.js`, `smoke-loader.js`, and the referenced, cleared media: `assets/branding/{nash-wordmark.svg,skull-logo2.png}`, `assets/decorative/{hero-blackwork.webp,oxblood-rose.webp,preloader.gif}`, `assets/photography/{artist-portrait.jpg,artist-achievements.jpg,artist-process.jpg}`. Include only referenced cleared fonts and required notices. Bundle admin assets behind Access. Do not expose source shells, migrations or the manifest itself. Scan the artifact for unlisted files, baseline gallery paths and duplicated gallery content. Route checks must also cover prior hosting, not just the new bundle.

| Evidence in tree | Release decision |
|---|---|
| `styles.css` references `fonts/brand.ttf`, SHA-256 identical to root `Angel wish.ttf`. `fonts.css` declares Barlow Condensed, Cormorant Garamond, Inter and UnifrakturMaguntia WOFF2; each family has an OFL text. | Keep applicable OFL notices; those notices do **not** clear the separate brand TTF. Confirm commercial web embedding rights. If absent, obtain permission or approve a visually verified change removing/substituting its CSS reference. Do not silently omit a requested font. |
| Wordmark derived from approved concept; hero described as generated. Artist photographs, tattoos/subjects, skull marks, rose texture and smoke GIF have different provenance. | Obtain owner's distribution and client/photographer permissions as applicable; record sources/terms. Visual approval is not evidence of a license. Never import decor or artist portraits as portfolio works. |
| Root `Like A Stone [glO58_4sXWM].mp3`, `sound.js`, `MagnificChaosPersonalUseRegular-x3J88.ttf`, `PAPYRUS.TTF`, `Deutsch-webfont.woff`, `Angel wish.ttf`, `img/noun-barb-wire-589991.svg`. | Unclear music, icon or font rights, including explicit personal-use naming. Exclude; no blanket copying of fonts, root media or `img/`. |
| `index2.html`, `app.js` (Swiper/jQuery), `style.css`, `style2.css`, Cordova `config.xml`; raw `img/`, `assets/gallery/`, unused `hero-original.jpg` and `skull-logo1.png`. | Exclude legacy pages, scripts, duplicate/raw photos and unused assets. Also exclude `tokens.json`, docs, session files, dotfiles, local state, environment config, tests and build inputs. Preserve source in Git. Verify response bodies/status at legacy paths. |

## Decisions required

DesignGuard/owner: approve single artist identity, IdP/MFA, domains, session duration and rights; confirm whether known copies on Git/former hosts meet the required withdrawal boundary. Artist: confirm JPEG-only phone workflow, sizes, storage/count caps, feature limit and no pending editorial revision for already-published edits. Engineer: measure decoder choice, D1 statement/CPU ceilings, cleanup grace period, retry retention, backup retention, recovery objectives and storage cost against the account plan. Operations: identify owner of the root CI workflow and approve independent staging and legacy cache/origin retirement. Until those gates close, no production-readiness claim.
