# Contributing to the Sarfati–Benichou family tree

This public repository builds the French family history site at
https://sarfati-benichou.fr/. Keep visitor-facing text in French. The tree
starts with Salomon Sarfati and Adrienne Benichou. Show their descendants
only as aggregate counts or general wording. Keep living relatives' names,
private research notes, local paths and account details out of public files.

## Where to make changes

- Edit `build_site.py` for rendering, archive links and source selection,
  `style.css` for presentation, and `images/` for the original illustrations.
  Preserve captions, credits and the context of family photographs.
- Edit `pedigrees.py` for reviewed tree positions, public siblings, display
  names, date labels, additional sources and profile notes. IDs are scoped
  to a branch. Position 1 is the root, 2n is the father of n and 2n+1 the
  mother. Repeated IDs can be intentional. Jacob Courchia and Sultana bent
  Chourakie each appear once visually and connect to both children.
- The separate private genealogy repository supplies each branch's
  `people-data.json`, `source-catalog.yaml`, source dossiers, transcriptions
  and scans. For factual corrections, check the original scan and update
  the underlying research when in scope. Follow that repository's instructions
  to refresh its exports. Check for public overrides in `pedigrees.py`.
- Everything in `docs/` is generated and tracked. A build replaces the whole
  directory. Check for existing work first. Never rely on hand edits there.

## Working with records

- Preserve the spelling in each act. List variants with their sources on the
  profile. Distinguish event dates from registration dates and mark estimates
  inferred from ages. Compare relatives, addresses and dates before merging
  identities. Use `RELATION_NOTES` for uncertain links and reserve
  `EQUIVALENTS` for established matches.
- Keep conflicting evidence visible. For example, Joseph's marriage (Sarfati
  S0031) names Simha Dahan as his mother. His death record (S0124) names
  Emma Benichou. Preserve both readings until evidence resolves the conflict.
- In `transcription.md`, keep the act's wording separate from interpretation.
  Use `[lecture ?]` for uncertain readings and `[illisible]` for unreadable
  text. Put Hebrew signatures in separate Hebrew-only paragraphs for RTL
  rendering. Put attribution, position and other commentary under
  `## Notes de transcription` in blank-line-separated paragraphs such as
  `Signatures: ...` or `Filiation: ...`. These appear in the green box.
- Link to Geneanet and ANOM when available. Label an unverified register
  separately from a verified view. Keep SHA-256 scan filenames for integrity,
  deduplication and stable links. Review each newly public scan and transcript.

## Build and review

From the repository root, use Python 3 with PyYAML or Ruby available.
Replace the example paths with local checkouts. The research root contains
both `sarfati/` and `benichou/`. The optional municipal catalogues support
archive links. Omitting them can cause unrelated link changes.

```sh
git status --short
python3 build_site.py --research /path/to/genealogy \
  --catalogues /path/to/algeria-civil-records/catalogues
git diff --check
git diff --stat
git status --short
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Without private data, preview the committed site using the last command.
Report any rebuild or checks you could not perform. Never serve the private
research directory.

- Open http://127.0.0.1:8765/ and follow affected cards through profiles to
  acts, scans, downloads and source links. Check the transcription and notes.
- For layout changes, check both branches on desktop and phone widths. Each
  tree should scroll horizontally on mobile. Keep both date rows visible,
  including unknown dates, and city names only on cards. Put street addresses
  and occupations on profiles. Preserve visible keyboard focus and avoid
  underlining button text on hover.
- Review generated changes for unrelated deletions, broken links and private
  information. Include relevant generated files with their source changes.

## Publishing

Respect preview requests and wait for approval before publishing a preview.
Only push when authorized. Verify the target is `rapsar/sarfati-benichou`.
Changes to `docs/**` or `.github/workflows/pages.yml` pushed to `main`
trigger GitHub Actions to deploy `docs/` directly. A documentation-only
change to this file needs no rebuild or deployment.

Keep the workflow's exact hostname check. If it fails, stop deployment and
report the mismatch. Never change or deploy to lucidluminescence.org.
After an authorized deployment, verify the workflow and the affected live
HTTPS pages before reporting success.
