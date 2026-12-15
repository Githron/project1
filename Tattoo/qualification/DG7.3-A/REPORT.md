# DG7.3-A · Nash Tattoo qualification gate · 2026-12-16

**Hold before backend implementation.** The transaction design is viable on two versions of SQLite. A host codec produced small, clean WebPs for the approved gallery. Neither result establishes a secure, zero-recurring-cost Cloudflare ingest path. The next decision is approval for **one offline Linux qualification run** with the pinned test dependencies below. There is no need to buy a domain, provision Cloudflare, or change the Studio Manager to make that decision.

## Preflight

| Check | Observation |
|---|---|
| Git identity | Local origin `https://github.com/Githron/project1.git`; root `~/tattoo-project`; project `Tattoo/`; `feature/gallery-admin` at accepted HEAD `2f677d72743532463c964f9b20b19ed08d92b50a`. No remote Git query. |
| Baseline | `nash-v0.5^{commit}` = `3380e8488afb0b0e20b1ec14084727963eaf89c1`; both baseline and accepted architecture pass `merge-base --is-ancestor … HEAD`. Pages, CSS, scripts, fonts and assets used for comparison have no Git diff from that tag. |
| Status | Clean tracked index and working tree before testing. Four pre-existing untracked `session-*.md` files (two in the root, two in `Tattoo/`) left untouched and excluded from all inputs, outputs and serving paths. All additions listed below are uncommitted. |
| F5 | Discovered Claude-Mem `work_state_read`, `work_state_write`, session context and scoped search tools. Default read including closed lists returned completed DG7.2-C labelled `project=NashTattoo` with three verified product paths. **Mismatch:** the subsequent new DG7.3-A list write acknowledged storage in `tattoo-project`. The prior item's project field did not establish this session's write destination. One noncanonical DG7.3-A entry was created; no canonical registration is claimed. No duplicate, migration, edit to old records, or configuration change. Use this report for handoff until the owner verifies routing. |
| Authority | [Architecture](../../docs/designguard/DG7-ARCHITECTURE.md), [implementation plan](../../docs/designguard/DG7-IMPLEMENTATION-PLAN.md), [acceptance matrix](../../docs/designguard/DG7-ACCEPTANCE-CRITERIA.md) read at accepted HEAD. All **41** rows remain intact: S01–09, C01–08, I01–05, U01–07, M01–05, F01–04, H01–03. This report closes no implementation acceptance row. |

## Executed evidence

| Lane / entry point | Actual result | Limit of the result |
|---|---|---|
| Native Termux, `transactions.py` | **6/6 passed**, Python 3.14.10 / SQLite 3.54.1. | Disposable SQLite files with real independent connections; synthetic photos, ledger and audit. No D1. |
| Ubuntu 26.04 ARM64 under existing PRoot, same script | **6/6 passed**, Python 3.14.4 / SQLite 3.46.1, glibc 2.43. | A Linux userspace on the phone's kernel; no supported standalone Linux runner demonstrated. |
| Native Node 24.22.3 and Ubuntu Node 26.13.1, `bounded.test.mjs` | **2/2 passed in each**. Two simultaneous streams accepted exactly 8,388,608 B apiece. At 8,388,609 B reader cancellation and rejection worked with missing and falsely low Content-Length. | Real Web Streams with generated chunks, no HTTP upload or codec behind them. One native `node --test` process-tree run: 98,144 KiB max RSS, 1.194 s user / 0.148 s system including startup/tests. This is neither per-request CPU nor isolate memory. |
| Native Pillow 13.0.0 / libwebp & `dwebp` 1.6.0, `media.py` | **32/32** outputs decoded: two per pinned seed and two from a small synthetic two-color JPEG with EXIF orientation 6, synthetic GPS, comment and sRGB profile. Seed totals: **1,144,874 B display + 444,910 B thumbnails** versus 9,728,783 B sources. Tagged 96×48 sample became 48×96 without upscaling, correct red/blue ordering. | Host decode, orientation, sRGB conversion for tagged input, resize and fresh WebP quality 82 (trial value). Exact RIFF/chunk bounds, one still payload, sizes and metadata exclusion checked; separate CLI decode shares libwebp. Not an independent codec implementation, strict JPEG validator, proof of perceptual parity, or Cloudflare output. Seeds are below 1920 px; large phone exports still needed. |
| Termux Chromium 157.0.8103.78 / Playwright 1.65.1, `baseline.cjs` | **6/6 screenshots** from a loopback allowlist reading only pinned Git blobs. Verified all 15 gallery links, desktop 01/02/03/05/06 and mobile 01/02/03/05; gallery lightbox opened and Escape closed it. Zero observed page/console errors, failed requests or HTTP errors. | Reference capture only. Fresh isolated contexts, one browser, DPR 1, 390×844 and 1440×900, en-US, UTC, normal motion; smoke completed, fonts ready, all referenced images decoded. Full pages plus first open gallery dialog. Contact-sheet inspection confirmed loaded photos, mobile two-by-two, desktop featured strip and first-photo dialogs. No candidate/diff, axe, Lighthouse or full breakpoint sweep. |
| Linux `linux.py` | Ubuntu startup guard executed: **blocked: project-local pinned Wrangler not installed**. Native Android/Bionic has neither Wrangler nor workerd on PATH. Linux also lacks Pillow. | Neither local D1/R2 nor the low-fidelity Images binding executed. No edge request, staging identity, billing counters, or deployment. |

### What SQLite established

- A bound equality against the singleton revision inserted into a `CHECK(ok=1)` table fails as a **statement**, unlike a conditional update matching zero rows. Delete the successful guard row within the batch. Two writers starting together with revision 0 produced one commit/revision/audit and one constraint failure. A later unique-position failure rolled back an earlier slot change, revision and audit remained at 1. SQLite `ABORT` alone does **not** undo earlier statements: the Python transaction context rolled back on error. The Linux probe must independently observe D1 `batch()` rollback.
- A disjoint positive offset, then one `json_each` assignment, swapped positions without violating uniqueness. A second connection read the original order before commit and the entire new order after. Slots stayed independent. Missing/extra/duplicate order IDs, duplicate slots, slot 6, a draft retaining a slot, and nonpositive positions failed. Clear-and-reassign produced contiguous slots without changing positions. Offset 250 assumes committed positions are contiguous within the 250-photo cap.
- Ready + retiring bytes left exactly one 6 MiB reservation: simultaneous inserts gave one winner and one storage rejection, exactly 536,870,912 B charged. One byte short rejected admission. With byte capacity available, two outstanding reservations blocked a third. First warning byte is **429,496,730**; checked immediately below, at and above via integer comparison. At 250 nondeleted photos create failed; tombstoning freed one place. The backup budget cannot admit a live replacement. Fixture aggregates do not prove accurate inventory, lease cleanup, receipt replay, backup restoration or D1 statement/row costs.

### Reproduce

From `Tattoo/qualification/DG7.3-A/`, no install for these phone commands:

```sh
python3 -B transactions.py
node --test bounded.test.mjs
python3 -B media.py
NODE_PATH="$HOME/playwright-test-native/node_modules" PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 \
  PLAYWRIGHT_BROWSERS_PATH=0 node -r "$HOME/.local/share/playwright-termux/platform.cjs" \
  baseline.cjs reference-repeat
```

Use a **new** output directory for each capture. Direct upstream Playwright initially rejected Android; the existing Termux platform preload was needed. An initial lazy-image wait stalled; the final capture requests eager loading before decode. The original browser compatibility wrapper and approved source are unchanged. Compare candidate against the saved references under identical settings; do not rebaseline to pass.

## Linux harness and minimum dependency proposal

`linux.py` starts **only** project-local `wrangler dev --local` on loopback, with an empty temporary home, explicit fake local D1/R2/Images bindings, fresh persistence, no inherited Cloudflare environment and metrics off. It runs a valid batch then injects a stale assertion *after* a write: expect rejection and the prior revision. A generated JPEG goes through two sequential Images operations; read back the two emulated R2 objects and independently inspect RIFF, decode, dimensions and absence of metadata. Fixture routes have no production role. Each run disposes of its process group/state. A red result, including a simulator that loses orientation or returns an extended container, is evidence to investigate, not a reason to loosen the checks.

**No package installed.** Resolved registry metadata only (`--package-lock-only --ignore-scripts --no-audit --no-fund`). Lockfile v3 contains 136 non-root entries including platform alternatives, all with exact versions, registry integrity and license fields. No project `node_modules`. `package.json` has **one direct JS dev dependency**, no production dependencies. Main pins:

| Component | Version | License / installation need |
|---|---|---|
| Proposed runner | Ubuntu 24.04 LTS, native x64 or ARM64, glibc ≥2.35; pin Node 26.13.1 / npm 11.20.0 for this run | Preinstalled runner preferred (Node MIT plus bundled notices; npm Artistic-2.0). Native Android is not this target. PRoot does not qualify workerd sandbox behavior. |
| Wrangler | 4.173.1 | MIT OR Apache-2.0. Only direct npm install requested, via committed-to-review lockfile. |
| Miniflare / workerd + matching OS binary | 5.20261208.1 / 1.20261208.1 | MIT / Apache-2.0. Transitive; keep platform-specific optional packages. |
| Local image emulation / bundling | sharp 0.35.5; `@img/sharp-libvips-linux-{x64,arm64}` 1.3.4; esbuild 0.28.2 | Apache-2.0; LGPL-3.0-or-later with bundled notices; MIT. Test machine only. Full resolved package/license inventory is `package-lock.json`; no vendoring into a Worker. |
| Host output inspection | Python 3.14.10 (PSF-2.0); Pillow 13.0.0 (MIT-CMU) with JPEG, WebP and LittleCMS support | Reuse preinstalled interpreter/codec where available; otherwise separate approval for a pinned Python environment and Pillow wheel. `dwebp` 1.6.0 (BSD-3-Clause) is needed for the phone comparison only. |
| Reference capture only | Git 2.56.1 (GPL-2.0), Chromium 157.0.8103.78 (BSD plus third-party notices), Playwright 1.65.1 (Apache-2.0) | Already installed on phone; do not add browser packages to the Linux smoke harness. SQLite is provided by Python (SQLite public domain). |

**After dependency approval only:** use a disposable copy on supported Linux with no account credentials or cloud config. Use the lockfile's registry integrity and normal platform-specific binaries; install `npm ci --include=optional --no-audit --no-fund` in this directory, supply the pinned Python/Pillow host tools, then disable outbound network while retaining loopback. Run `python3 -B linux.py` twice in fresh state, then the SQLite/stream tests above. Keep only sanitized results; no need for GitHub Actions or a repository-root workflow. No installation, root workflow, or remote fallback is part of this handoff.

## Images contract, bounded validation and measurements still required

[Cloudflare Images binding](https://developers.cloudflare.com/images/optimization/binding/) takes `ReadableStream<Uint8Array>` (documented service input ceiling 20 MB). `.info(stream)` reports format and, for raster, dimensions/size. It does not promise exhaustive JPEG integrity validation. Use a fresh bounded stream for each consumer; private bytes need no URL. `input(stream).transform({width:edge,height:edge,fit:"scale-down"}).output({format:"image/webp",quality:82,anim:false})` resolves to a result; `.response()` exposes the body and format-derived Content-Type. A still-output request does not prove the input was single-frame. Test metadata policy on **output bytes**. Neither request options nor response headers attest that a decode was strict, GPS was stripped, color correct or an object safe to publish. Local Wrangler Images is explicitly low fidelity; do not enable its remote mode.

| Trial on Linux, then bounded staging where applicable | Required evidence / stop condition |
|---|---|
| Before body | Verify artist/Origin/CSRF, revision/lease, count, ≤2 active ingests, live storage and transform allowance. Reserve 6 MiB (5+1); retain replaced and retiring bytes. Expiry is not proof an in-flight writer has stopped. |
| Input stream | Count/hash actual chunks once; early refuse declared oversize but never trust a small/absent length. Test 8 MiB−1/exact/+1, slow/abandoned input, bounded time/number of tiny chunks and cancellation. Only authorized binary JPEG. Bad media type/signature → 415, resource caps → 413, malformed → 422. Reject truncated scans, trailing data/second image, MPO, non-image, SVG and animated fixtures. Check SOF width/height, ≤8,192 per side and ≤20,000,000 pixels before expensive work; test below/exact/above each independently. Require strict single-image decode through end-of-stream. No validator qualified yet. |
| Renditions | Portrait/landscape, small tagged image, typical phone exports, largest legal and highest-entropy legal JPEGs. Normalize orientation and color, never upscale/crop. Decode both outputs using a separate implementation on the qualification host; verify dimensions, aspect, MIME, actual length, digest, one frame and no EXIF/GPS/ICC/XMP/comments/extra data. Try exact/one-over 5 MiB and 1 MiB outputs with an injected stream. Review tattoo linework/color at high DPR. A clean narrow container policy may reject a valid service variant; inspect before broadening. |
| Allocation and time | No raw raster in Worker: one 20 MP RGBA surface is 80 MB. Two active requests already require up to 16 MiB of bounded compressed input. Sequential output buffers can add 5 MiB per request; also budget retained buffers/views (a short view keeps its whole backing allocation), previous outputs awaiting GC, native copies, chunk queues, hashing, JWT, binding and runtime overhead. This is a **partial allocation count**, not an upper bound. Test one/two overlapping worst cases including slow R2, retries, rejection, abort and concurrent reads. Sample process RSS/high-water and CPU on isolated Linux, baseline then repeated whole requests; distinguish worker from codec/emulator processes and record p50/p95/max, latency, errors and output sizes. Require a conservative aggregate allocation bound if edge memory is unobservable. |
| Failure and commit | Inject failed transform/exhaustion, timeout, short/oversize/corrupt output, partial R2 pair, response loss, stale finalization and delayed cleanup. Never serve, redirect to or retain original; do not switch D1 pointer until both verified writes, auth/revision/lease recheck and atomic commit. Old pair remains active; unreclaimed private objects stay charged. Verify no double-charge on retry. The harness stores only synthetic objects for inspection and does not implement this state machine. |
| Separate edge gate | Only a separately approved Free staging run can test managed decoder behavior, entitlement, CPU/errors and actual routing/Access. Aim for worst observed **≤8 ms Worker CPU** and **≤100 MB aggregate isolate memory** with margin below 10 ms/128 MB; include JWT, hashing, validation and finalize, not just time awaiting transforms. If strictness, memory or CPU cannot be established on Free, pause uploads. Do not substitute a paid plan or local performance result. |

## Zero-recurring-cost decision

- **Storage model, not account telemetry:** 10,000,000,000 B R2 Standard envelope − 7 GiB ChatCode cap − 512 MiB live − 512 MiB private backups = **1,410,065,408 B** illustrative remainder before other consumers/staging/restore. Budget peak overlap, expiry and restore without deleting the last verified backup. Request owner-supplied aggregate usage, retention and restore objectives, not credentials.
- [Images Free](https://developers.cloudflare.com/images/pricing/) documents 5,000 unique transformations/month, no charge for `.info()`, refusal of new transformations at exhaustion (9422). Two sizes/version means at least 30 calls to seed, 500 for 250 new versions, before retries, changes or other tenants. Budget attempts conservatively; current docs describe monthly deduplication by source/parameters. No transforms on reads, no paid Images storage, no original fallback. Verify actual account plan and metering independently.
- Example only: 1,000 full 15-thumbnail gallery loads/day → 16,000 Worker requests/day, 15,000 R2 reads/day (~450,000/30 days), plus D1 primary reads for every public decision. Include lightboxes, bots, other tenants, indexed writes, deletes, backups, LIST/COPY and restore. Compare [Workers](https://developers.cloudflare.com/workers/platform/limits/) 100k requests/day, [D1](https://developers.cloudflare.com/d1/platform/pricing/) 5M rows read/100k written per day and 5 GB, [R2 Standard](https://developers.cloudflare.com/r2/pricing/) 1M Class A/10M Class B monthly. A Nash quota cannot enforce account-wide spend. Unknown headroom or unenforceable overage means **no $0 sign-off**.
- Preserve separate public/studio `workers.dev` hosts, single artist Access + MFA and Worker verification, private R2 and primary D1 authorization on every media read. Later stage must demonstrate private bucket/alternate hosts, expiry/revocation, warmed-edge withdrawal, and independent emergency block if a withdrawal cannot commit. Keep reversible Unpublish and confirmed permanent deletion. Rights, former hosts, backups, mobile artist flow and dark Studio Home/Works/Featured/Settings remain owner/release gates.

## Exact project additions

All paths relative to `Tattoo/qualification/DG7.3-A/`:

```text
REPORT.md
baseline.cjs
baseline/gallery-1440.png
baseline/gallery-390.png
baseline/index-1440.png
baseline/index-390.png
baseline/lightbox-1440.png
baseline/lightbox-390.png
bounded.mjs
bounded.test.mjs
linux.py
media.py
package-lock.json
package.json
probe.mjs
transactions.py
```

**Next action:** approve the locked Linux test toolchain and an isolated runner; have the F5 owner verify canonical session routing separately. Reassess after two local workerd runs and the strict validation/resource cases above. Any Free staging sample needs its own later authorization and account-wide budget evidence. Stop here before persistence, Studio Manager or public application implementation.
