# Human annotation protocol — first pass

Input: outputs/private_annotation_queue.csv (local private research data).
Selection is stratified by keyword-predicted category and favors explicit candidates.
This is deliberately NOT a representative random population sample.

## Important definitions
Correction = the user points to an error, failed requirement, or constraint
violation in a preceding assistant response. Requests for additional detail alone
are not corrections. Frustrated tone alone is not proof.
Verified fix = an observable run/test/artifact demonstrates the issue was resolved;
an assistant message saying "fixed" does not suffice.
Evidence = the actual source file plus role-heading index and SHA-256 pointer.
A category assigned by lexical rules is only a suggestion.

## Labels
correction_label:
- confirmed : specific defect or rejected behavior in preceding assistant content
- clarification : asks for clarification or explores correctness without asserting error
- new_instruction : changes target/requests extra work but no grounded correction
- false_positive : no correction at all
- insufficient_context : incomplete or malformed exported message

fix_verified: yes / no / insufficient
actionable: yes / no
source_complete: yes / no / unknown
sensitive: yes / no

## Procedure
1. Open the indicated Markdown source locally and locate the specified role-heading index.
2. Read the preceding assistant segment and subsequent repair / execution evidence.
3. Annotate independently; do not accept a keyword hit as positive by default.
4. Record short generalized corrective rule, source span and why it matters.
5. A separate reviewer independently annotates the same random subset.
6. Resolve disagreements and publish only aggregated redacted labels.
7. Draw a separate uniformly sampled set of *unmatched* user segments for recall.

## Common failure modes
- "怎么了" may be a normal follow-up, not an actual fault.
- Large restored exports may have headings but miss tool calls.
- "已修复" claims in assistant messages are not verification evidence.
- A single user segment may contain multiple errors (multi-label for later phase).
- Duplicate snapshots must not be counted as independent confirmations.
