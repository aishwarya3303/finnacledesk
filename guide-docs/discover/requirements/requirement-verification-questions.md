# Requirements Verification Questions: Module 2

## Questions

### Q1: Score boundary behavior
When calculating the score as `1 - cosine_distance`, should we clamp negative values to 0, or can we assume Chroma never returns a distance > 1?

**Options:**
- A) Always clamp: `max(0, min(1, 1 - distance))` to ensure 0-1 range even if Chroma behaves unexpectedly
- B) Simple subtraction: `1 - distance` and trust Chroma's cosine distance is always 0-1
- C) Clamp only negative: `max(0, 1 - distance)` assuming distance can't exceed 1
- D) Other (please describe)

**Recommended:** A — Defensive coding ensures score is always 0-1 as the spec requires.

**[Answer]:** A

---

### Q2: Empty passages list in found_rule_ids
If the search found no passages (empty list), and the reply names rule IDs, what should `found_rule_ids()` return?

**Options:**
- A) Empty list — no passages means no IDs to validate against
- B) All IDs found in the reply — treat it as if everything is valid when there's nothing to check
- C) Raise an error — this shouldn't happen in normal operation
- D) Other (please describe)

**Recommended:** A — Consistent with "only IDs the search found", which is none if passages is empty.

**[Answer]:** A

---

### Q3: Rule ID extraction order in found_rule_ids
"In the order the reply first names them" — if the reply says "FIN-001, FIN-003, and FIN-001 again", should the result be:

**Options:**
- A) `["FIN-001", "FIN-003"]` — first occurrence order, no duplicates
- B) `["FIN-001", "FIN-003", "FIN-001"]` — exact order including duplicates
- C) `["FIN-001", "FIN-001", "FIN-003"]` — all occurrences in order found
- D) Other (please describe)

**Recommended:** A — "first names them" suggests first occurrence only, and showing duplicate sources makes no sense.

**[Answer]:** A

---

### Q4: Rule text boundaries
When splitting rules, the text should run "from the end of its heading to the start of the next heading". Should this:

**Options:**
- A) Include the newlines immediately after the heading, keeping paragraph structure intact
- B) Strip all leading/trailing whitespace from the text
- C) Strip only trailing whitespace, preserve leading paragraph breaks
- D) Other (please describe)

**Recommended:** B — Cleaner passages, and `.strip()` is the Python norm. The test checks "2,500" is in the text, not spacing.

**[Answer]:** A

---

### Q5: Handling malformed or missing rules
If the handbook has content between rules that doesn't match the `RULE_ID_PATTERN`, should we:

**Options:**
- A) Ignore it — only extract sections with valid rule headings
- B) Include it as an unlabeled passage
- C) Raise an error — the handbook should always be well-formed
- D) Other (please describe)

**Recommended:** A — The pattern defines what a rule is. The handbook has an intro section before FIN-001 which we should ignore.

**[Answer]:** A

---

### Q6: TOP_K and actual result count
If the collection has fewer than TOP_K passages, should `search()`:

**Options:**
- A) Return all available passages (fewer than TOP_K)
- B) Pad with empty results to always return exactly TOP_K items
- C) Raise an error
- D) Other (please describe)

**Recommended:** A — Chroma will return what's available. The test says "len(passages) <= handbook_search.TOP_K".

**[Answer]:** A

---

## Assumptions

1. **Chroma collection query behavior**: The collection's `.query()` method with `n_results=TOP_K` returns a dict with keys `ids`, `distances`, `metadatas`, and `documents`, all as lists within lists (one inner list per query).

2. **Single query at a time**: We're querying with one question at a time, so we extract the first (and only) inner list from Chroma's nested result structure.

3. **Score interpretation**: A score closer to 1 means more similar. Since cosine similarity is typically 1 for identical vectors and 0 for orthogonal, and Chroma returns cosine distance (not similarity), `score = 1 - distance` correctly converts distance to similarity.

4. **Rule ID format is strict**: The pattern `\b[A-Z]+-\d{3}\b` means only IDs like FIN-001, AUTO-001, etc. are valid. Partial matches like "FIN-01" or "FINN-001" are ignored.

5. **Case sensitivity**: Rule IDs are uppercase in the handbook and in replies. The pattern matching is case-sensitive.

6. **Full content format**: The `full_content` field should be `"{rule_id} {title}\n\n{text}"` exactly as the docstring shows, which gives Gemini context when embedding.
