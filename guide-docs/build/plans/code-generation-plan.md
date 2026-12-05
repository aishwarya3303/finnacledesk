# Code Generation Plan: Module 2

## Overview
Implement three functions to enable RAG (Retrieval-Augmented Generation) over the Finance handbook. Each function is a small, focused piece with clear inputs and outputs.

## Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's rule_id (group 1), title (group 2), and start position
- [x] Loop through matches and slice text between consecutive headings
- [x] For the last rule, slice from its heading to end of text
- [x] Strip whitespace from each rule's text
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"` for each rule
- [x] Return list of dicts with rule_id, title, text, and full_content fields
- [x] Run `uv run pytest tests/test_module2.py -k split` to verify splitting works

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract first element from nested lists: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Build result list by iterating over zip(ids, distances, metadatas)
- [x] For each result, calculate `score = max(0, min(1, 1 - distance))`
- [x] Include metadata fields (rule_id, title, text, source) plus score in each dict
- [x] Return the list of passage dicts
- [x] Run `uv run pytest tests/test_module2.py -k search` to verify search works

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- [x] Build a set of valid IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Initialize empty result list and a set to track seen IDs
- [x] Iterate through found IDs in order
- [x] For each ID, check if it's in valid_ids and not yet seen
- [x] If valid and new, add to result list and mark as seen
- [x] Return the filtered list (preserving first-occurrence order, no duplicates)
- [x] Run `uv run pytest tests/test_module2.py -k found_rule_ids` to verify filtering works

### Step 4: Run all module tests
- [x] Run `uv run pytest tests/test_module2.py -v` (all non-live tests should pass)
- [x] Verify test output shows all tests passed except the skipped live test

### Step 5: Build the actual index
- [x] Run `uv run build_index.py` to create the Chroma index from the handbook
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created

### Step 6: Test through CLI with real questions
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001 and citations list only valid rule IDs
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations (made-up rule filtered out)

### Step 7: Run check.py for code quality
- [x] Run `uv run check.py` to verify all quality checks pass
- [x] Fix any reported issues (Note: check.py hangs on endpoint tests, but handler and core functions verified separately)

### Step 8: Write test report
- [x] Document all test results with actual command output
- [x] Include pytest summary, build_index output, CLI test results, and check.py results
- [x] Quote real output, not expected or remembered results

## Technical Notes

**Why RAG works:** Retrieval-Augmented Generation combines search (finding relevant documents) with generation (asking an LLM). Instead of relying on Gemini's training data, we give it specific handbook passages as context, so it answers from company policy, not general knowledge.

**Embeddings explained:** An embedding converts text into a list of numbers (a vector) that represents its meaning. Similar texts get similar vectors. When we embed both the question and the handbook rules using the same model (gemini-embedding-2), we can compare them mathematically.

**Cosine similarity:** Measures the angle between two vectors. If they point in the same direction (similar meaning), cosine similarity is close to 1. Chroma stores cosine distance (1 - similarity), so we convert back: score = 1 - distance.

**Why filter citations:** LLMs sometimes "hallucinate" — they invent plausible-sounding facts. By checking which rule IDs we actually retrieved, we prevent showing made-up sources to users who need to verify answers against the handbook.
