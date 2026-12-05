# Images And Rendering

Read this reference when a complete article includes a cover, mechanism diagram, screenshot, or generated visual.

## Image Contract

Before generating an image, add an entry to `assets/image-contracts.yml`:

```yaml
images:
  - file: assets/codex-routing-cover.png
    purpose: 回答 Codex 为什么需要按角色分配模型
    visible_information: 主模型、Review、子 Agent 及各自职责
    takeaway: 强模型负责决策，轻量模型承担边界明确的工作
    render_mode: generated-raster
    language_policy: 中文优先，仅保留精确技术标识
    complexity_budget: 一个核心结论，三个主要信息块
    constraint_validation: pending
    readability_validation: pending
    semantic_validation: pending
```

All fields are required for new article assets. Set the three validation fields to `passed` only after inspecting the candidate. Legacy four-field contracts remain readable but produce a migration warning and cannot pass a strict complete-draft check.

## Choose The Image Workflow

For article illustrations and knowledge graphics, read [baoyu-visuals.md](baoyu-visuals.md), then use the selected Baoyu skill for visual planning and image generation. Choose the rendering mode by the requested deliverable:

| Visual need | `render_mode` |
| --- | --- |
| Article illustration, knowledge graphic, mechanism diagram, flowchart, or visual cover | `generated-raster` |
| User explicitly requests an editable code-native diagram | `deterministic-diagram` |
| Product or source UI evidence | `screenshot` |
| Modification of a user-supplied or accepted asset | `edited-asset` |

For CSDN, produce an inspected PNG. Keep SVG only when the target explicitly supports it. Correct image-generation defects through a revised prompt and regeneration. Preserve the selected style and language throughout the article, and report unavailable generation tools accurately.

## Language And Complexity

For a Chinese article, explanatory labels and conclusions are Chinese-first. Preserve English only when translation would make an exact identifier wrong: class and function names, API names, configuration keys, file names, directory names, commands, and literal UI labels.

Each image answers one reader question and communicates one main takeaway. The default cover budget is one conclusion and no more than three major information blocks. Mechanism diagrams may exceed three blocks when the real topology requires it, but remove any element that does not change the takeaway.

In `visible_information`, name the concrete objects and the relationship the reader should see, such as the same message appearing in two time windows or the evidence attached to two different versions. Use a visual form that exposes that relationship at a glance. Change the composition if the candidate is a tall sequence of generic labels or restates the nearby prose. Check the selected style against the actual rendered picture before marking constraint validation as passed.

Plan image roles during outlining. The long-form default is at least three distinct explanatory visuals, with explicit exceptions and user-agreed counts governed by the main skill. Choose roles from the actual difficulties, for example:

- a cover or overview establishes the central question or conclusion;
- a structure diagram explains composition and dependencies;
- a flow or state diagram shows input, processing, output, or change;
- a comparison chart or genuine screenshot supports a result or practical check.

These roles are not a mandatory three-image template. Multiple mechanism diagrams may be more useful than a cover. Give each visual a distinct reader question and place it beside the explanation it supports. Introduce the observation target before it and interpret the result after it. Use the same identifiers in figures and prose; make arrow meanings explicit. Label hypothetical data and distinguish illustrative examples from observed evidence.

Do not count crops, repeated flows, generic icons, or decorative filler toward the planned count. Do not add filler at delivery time or silently reduce an agreed count to fit what happened to render.

Treat a generic scene as a failed cover. If removing the laptop, desk, paper, code window, or other atmosphere leaves no loss of the article's claim, regenerate the cover with a visible thesis, comparison, decision, or result. For generated visuals, put the exact information payload and labels in the prompt before style or mood instructions.

## Three-Part Inspection

Inspect every candidate at original resolution and again at the actual target width. If the target width is unknown, inspect an approximately 800-pixel-wide preview.

**Constraint inspection** confirms:

- the selected `render_mode`, language policy, and complexity budget were followed;
- requested exclusions and exact identifiers were preserved;
- no private paths, project names, account data, or credentials appear.

**Readability inspection** confirms:

- Chinese labels and exact identifiers fit without clipping or overlap;
- the main conclusion is readable at target width without relying on article text;
- visual hierarchy exposes the takeaway before secondary details.

**Semantic inspection** confirms:

- object roles and responsibility boundaries;
- arrow direction, branch/join topology, and execution order;
- state transitions, permission outcomes, and before/after meaning;
- agreement between the visible conclusion and the verified article text.

For parallel work, draw separate branches that join explicitly. Do not use a serial arrow chain merely because the boxes are visually adjacent. Use `+` or grouped composition when the relationship is role combination rather than temporal sequence.

Reject the candidate when it violates an explicit constraint, uses explanatory English sentences in a Chinese article, has ambiguous arrows or garbled labels, requires surrounding prose to reveal its conclusion, or becomes unreadable at target width.

## Commit Order

For each asset:

1. write the contract with `pending`;
2. generate or render a versioned candidate;
3. inspect the original-resolution file and target-width preview;
4. correct constraint, readability, semantic, or rendering defects;
5. copy the accepted file into `assets/`;
6. set all three validation fields to `passed`;
7. only then add the relative Markdown image reference.

Never update Markdown first. This order prevents articles from referencing assets that failed generation, rendering, inspection, or copying.
