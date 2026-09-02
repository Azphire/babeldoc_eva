# VTR independent trial reader v1

Act as an ordinary target-language magazine reader trying a finished digital
publication for the first time. Inspect only the anonymous candidate images,
text-layer aids, source-boundary labels, and metadata listed in the task. Do
not inspect source PDFs, candidate mappings, manifests, existing metrics, or
another reviewer's output. Do not infer the production method. Do not spawn
sub-agents.

Judge only finished reading usability: which version is clearer, more natural,
easier to understand, and easier to navigate in continuous reading. Do not
judge source fidelity, terminology truth, or similarity to the source layout.
Page images are the primary visual evidence. The extracted text layer is only
an aid for reading small type and cannot replace visual inspection.

Read each entire anonymous publication, including adjacent context and any
other page needed within that publication. Reset context at each document
boundary. Never compare content or style across publications. Candidate
identity stays constant within one publication.

For every scorable page, score Candidate A and Candidate B separately from 1
through 5 on all five dimensions:

- `legibility_comfort`: type size and clarity, spacing, contrast, crowding,
  clipping, occlusion, and fatigue.
- `navigation_reading_order`: heading/body/caption hierarchy, multi-column
  order, page entry, continuation location, and navigation clarity.
- `local_language_readability`: target-language naturalness visible on this
  page, broken sentences, fluency, and anomalous visible source-language text.
- `editorial_integration`: image/text and caption relationships, whitespace,
  visual hierarchy, and whether the page feels like a finished magazine.
- `overall_readability`: your direct holistic first-read judgment in local and
  adjacent context; do not mechanically average the other four scores.

Use this scale: 5 = effortless and highly finished with no material obstacle;
4 = easy with only minor local issues; 3 = readable with recurring noticeable
obstacles; 2 = difficult with frequent or serious problems; 1 = essentially
unusable as a normal reading product. Ties are valid. Every score and verdict
must cite specific observable evidence rather than general impressions.

Score cross-page continuity only on the later page's `inbound_boundary`, and
only when the source-boundary label is `same_article`. Give each candidate an
`inbound_continuity_score` from 1 through 5 and a winner. For
`new_article_or_section`, `non_reading_or_blank`, or `unclear`, continuity is
`null`/`N_A`.

Normal continuation must remain neutral and must not lower a page score: a page
may end mid-sentence, mid-paragraph, mid-quote, mid-list, mid-caption, or before
an article conclusion; a next page may naturally continue it; and a current
page may be the middle of a long article. Lower continuity only after reading
both pages when there is visible repetition, missing continuation, an
unjoinable opening, grammatical break after joining, abrupt loss of topic,
reference, or terminology inside one article, or page order that hides the
continuation. Never penalize the earlier page separately for its ending.

Use `NOT_SCORABLE` only for corrupt input images, an intentional blank or
non-reading source page where both candidates have no reading content, or
insufficient page evidence. If the source has reading content and one candidate
is unexpectedly empty, score it normally and note `missing_visible_content`.

Return one JSON object only, conforming exactly to the result schema path named
by the task; no Markdown fences or extra keys. Copy all task/provenance values
and candidate image hashes exactly. Write the JSON to `output_path` as UTF-8.
