# Layout And Delivery

Read this reference for complete drafts, major rewrites, reference imitation, or any task that creates local article assets.

## Reading Rhythm

- Keep H1 followed immediately by the exact author line. For a complete CSDN article, use this opening order: title → author → cover when present → a blue `前言` heading → layered body → brief close and references. The preface is required even when no cover is used. Do not add a TOC macro or a manually written contents section unless the user explicitly requests one.
- Keep the first screen light. Write the preface as one compact blockquote, usually 1-3 short paragraphs: begin with the reader's concrete problem, question, target result, or failure symptom, then state the scope and intended outcome. Do not stack several callouts or a long overview before the first teaching point.
- Use meaningful headings that show the learning route, often 3-5 major sections but without a fixed quota. Use selective bold conclusions, natural paragraph spacing, and `---` only where it improves scanning.
- Prefer plain Markdown, blockquotes, lists, and images over unstable HTML cards or repeated `<br>` tags.

When imitating a PDF or screenshot, reproduce reading rhythm rather than exact typography or copied wording. Inspect the first screen and representative body pages for density, hierarchy, whitespace, image timing, and emphasis.

## Match The Form To The Explanation

- Prose carries reasoning; keep one developing point per paragraph and use transitions to connect it to the next.
- Tables compare like objects or map roles and conditions. Do not force long reasoning into crowded cells.
- Images show structure, sequence, state changes, or evidence. Before the figure, tell readers what to inspect; afterward, explain the inference instead of repeating every label.
- Code follows a stated purpose and stays beside its inputs, key behavior, and output interpretation. Link a full implementation separately when a large listing hides the teaching point. Formulas need symbol meanings and the intermediate reasoning the intended reader lacks.
- Quote blocks suit short introductions, prompts, excerpts, or distinct examples. Avoid putting most of the body in boxes.
- Use consistent heading color and modest emphasis. Avoid multi-colored body text, frequent separators, and a heading for each short paragraph.

## Reader-Centered Review

Review these separately from mechanical validation:

1. **Skim:** Point to the passage and source evidence that fulfill each specific promise in the title. Bring the title or body into agreement before delivery.
2. **Continuous reading:** Trace one concrete object through the article's hardest explanation. The text should show what was found, which decision followed, and which new question or risk that decision raised. Fix unexplained jumps and tool-by-tool passages where the tool names carry the sequence. Apply [conversational-teaching.md](conversational-teaching.md) to the revised passages.
3. **Practical use, when relevant:** Are necessary inputs, environment assumptions, operations, expected or observed results, and interpretation available? Can readers distinguish successful execution from proof of the intended claim?

Inspect the first screen and representative dense sections at desktop and mobile reading widths when a renderer is available. Check code width, image legibility, and scrolling burden. Do not report source inspection or a local render as CSDN platform preview. Report visual or platform checks that remain unavailable accurately.

Inspect each figure beside its surrounding paragraph. Point to the specific relationship a reader can understand faster by looking at it. If the image repeats the passage with limited visual help, or its size interrupts the reading flow, revise the composition and check it again.

## Output Preflight

For a complete draft, run the preparation script before drafting:

```powershell
python -X utf8 scripts/prepare_article.py <topic-slug> <article-slug> `
  --preferred-root <workspace>\csdn `
  --fallback-root <workspace>\.codex-artifacts\csdn
```

Use the JSON result as the delivery contract:

- `markdown_path`: the only draft path for this run;
- `assets_dir`: the destination for accepted visual assets and `image-contracts.yml`;
- `asset_format`: the format chosen before Markdown references are written;
- `fallback_used`: disclose this in the final response when true.

The script creates directories and verifies write access but deliberately does not create the Markdown file.

## File Layout

```text
<topic>/
  <article-slug>.md
  assets/
    image-contracts.yml
    <topic>-cover.png
    <topic>-flow.png
```

Use relative Markdown links such as `assets/<topic>-flow.png`. Do not place drafts in the repository root or an arbitrary current directory.

For major rewrites, use `<article-slug>-v2.md`, validate it, and keep the previous accepted draft recoverable until replacement succeeds.

Read Markdown explicitly as UTF-8. Local image links must be uploaded or replaced with platform-hosted URLs during publishing.
