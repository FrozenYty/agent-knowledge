# Write a knowledge file

Use this procedure when the owner asks for an explanation or when a record needs revision. The
goal is one concept the reader can understand after reading, supported by public authoritative
sources and readable in a plain Markdown vault.

## Before you start

- Read [AGENTS.md](../../AGENTS.md) and [tools/library/README.md](../../tools/library/README.md).
- Run `python tools/tools.py check` and note any pre-existing problem.
- Read the generated catalog at [`library/catalog/index.md`](../../library/catalog/index.md) to
  see whether the concept already exists under another title, topic or alias.
- If the owner's wording hides the real concept, research first and choose the concept title
  from the sources. Do not turn the owner's sentence into the title by default.

## Create the record

1. Allocate an ID and scaffold the record with the owning command:

   ```text
   python tools/tools.py library new --title "Concept title" --summary "One or two sentences." --topic concept-topic --alias "alternative name"
   ```

   `--topic` may repeat; `--alias` is optional and may repeat. The command prints the `KNW…` ID.
   Do not hand-write or copy an ID.
2. Open `library/<ID>.md`. The frontmatter has `id`, `title`, `summary`, `topics`, `aliases` and
   `updated_at`; the H1 equals `title`.
3. Replace the scaffold body with the explanation. Write in Chinese, keep English technical
   terms where they are the concept, and define them in context. Address the reader's likely
   starting point and assumptions in the opening rather than assuming a profile.
4. Cite public authoritative sources inline at the claim with ordinary Markdown links. Use a
   direct link plus enough attribution for the reader to judge it: author or institution, year
   when useful, and a section or page locator when the claim is specific. Do not add a
   `sources` field or a bibliography block.
5. Keep the body standard Markdown and GFM: headings, paragraphs, lists, tables, standard links,
   fenced code and LaTeX math are fine. Do not use Obsidian-only wikilinks, embeds, callouts,
   comments, highlights or block IDs.

## Maintain the catalog

1. Run `python tools/tools.py library touch <ID>` after a content or metadata change. This sets
   `updated_at` to the current host-offset timestamp and regenerates `library/catalog/`.
2. If you changed files without `touch`, run `python tools/tools.py library index` before
   checking.
3. Inspect the generated `index.md`, `contents.md`, affected `topics/` page and `terms.md`.
   Never edit generated pages directly.
4. Run `python tools/tools.py check`. It must report zero problems. If the record fails because
   a field is missing or mistyped, fix the record, not the check.

## Revise or retire a concept

- Retitle by changing `title` and the H1 together; the ID and links stay stable. `aliases` may
  absorb the old name when it remains a plausible search term.
- Change topics or aliases freely; the catalog regenerates. Use only lowercase-hyphenated topic
  keys, for example `large-language-models`.
- If a record is wrong, edit it and touch it. There is no review state to clear and no file to
  move to a rejected folder; git keeps the history.
- To remove a record, the owner must ask explicitly. Delete its file, run `library index` so
  orphan views are removed, and never reuse the old ID.
