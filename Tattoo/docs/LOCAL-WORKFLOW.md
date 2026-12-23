# Gallery development and release

Work on `feature/gallery-admin`. From the repository root, run `node Tattoo/preview.cjs`
and open http://127.0.0.1:18964/ on the same device. Refresh after editing; Ctrl+C stops
the server. It serves the approved public files from the working tree, read-only.
It has no admin login, database connection or Cloudflare credentials.

Run the isolated checks from the repository root:

```sh
python -B Tattoo/qualification/DG7.3-A/transactions.py
node --test Tattoo/qualification/DG7.3-A/bounded.test.mjs
python -B Tattoo/qualification/DG7.3-A/media.py
```

The checks use temporary SQLite files, synthetic streams and disposable image outputs.
The media check needs Pillow and `dwebp`. Keep future admin fixtures, uploads and
credentials outside the public files and separate from production.

## GitHub Pages releases

1. Before each release, confirm the last successful Pages deployment and tag its
   commit `nash-live-<short-sha>` if not already tagged. Push only that tag.
2. Prepare a release branch from `origin/main` containing only approved public
   changes. Pages serves the repository root, so review the full diff for other
   projects, admin files, test data and configuration before merging via PR.
3. In GitHub Actions, review the Pages run for the merged commit and approve the
   `github-pages` deployment. Verify the live homepage, gallery and mobile menu.
4. To roll back, revert the release via a new PR, compare the affected files with
   the last verified tag and approve the resulting Pages deployment. Preserve
   unrelated changes on `main`.
