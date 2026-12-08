# Editorial portfolio — isolated review

A deliberately quiet, human-readable alternative to the production portfolio.

**Public preview:** https://yeop.net/_portfolio_previews/editorial-20261119-v2/index.html

## Direction
- No giant numerals, gradients, stock imagery, abstract engineering illustration cards, animated counters, or ornamental metrics.
- Warm white paper, one muted ink-blue accent, type hierarchy and thin lines.
- Actual Notion-sourced 12 professional projects, participation roles, dates, stacks and 79 duty statements remain visible via native details.
- First project expanded by default; remaining projects compact for scanning.
- Clear five-step career timeline, technologies and brief working approach.
- Hobby sites grouped last and clearly separated from professional work.
- Retains the user's own straw-hat profile photo and four genuine hobby site marks, including the AGF2026 GUIDE Shaya logo.
- Desktop sticky contents and sensible small-screen single-column layout.
- Explicit review banner and robots noindex/nofollow.

This is a **review-only artifact**. The maintained source lives under `review/simplified/preview/editorial/` and is published to `/_portfolio_previews/editorial-20261119-v2/` using a separate, allowlisted upload job. It never modifies `/web/.htaccess`, the production `main` release, or `mir.yeop.net`.

The design is original, not a copy of the GitHub profile or the separate portfolio site at https://sch0718.github.io/profile/. Its reference role was only the preference for clear chronology and plain technical prose.

## Release and automatic synchronization (2026-12-08)

- Public review URL remains unchanged: https://yeop.net/_portfolio_previews/editorial-20261119-v2/index.html
- Development branch for the maintained simplified version: `review/simplified`.
- Original untouched backup: `backup/editorial-review-20261119-v2`.
- On every relevant change to `main/site/index.html`, `Sync simplified portfolio with main` copies shared copy, 12 professional project details, career history, skills and the personal projects' names, URLs, logos and descriptions.
- The independent credential-owning MIR deploy workflow checks parity and refreshes the **existing review URL** safely with atomic replacement and rollback, without changing production or the MIR fan archive.
- This preview remains excluded from indexing.
