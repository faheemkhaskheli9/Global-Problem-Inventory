# Evidence and review standard

Every material claim must have a stable claim ID, problem ID, precise statement, scope, evidence source, locator (page/section/table), publication date, retrieval date, evidence type, limitations and assessment. Prefer primary research, systematic reviews, official datasets and standards; distinguish preprints, simulations, expert opinion and empirical findings. A DOI or URL is not proof that a claim is supported. Check corrections, retractions, contradictory findings, independence and applicability. Record negative results and conflicts of interest. Never invent citations or treat AI output as a source.

## Review gate
Unvalidated means no completed review; in_review means evidence collection is underway; validated means a bounded problem definition and its supporting claims were independently checked, not that the problem is solved. Record reviewer, date, decision, unresolved objections and evidence IDs. Require independent domain review for high-stakes claims. Keep personal data out of the public registry.

## Record format
data/research.json contains evidence records with id, problem_id, claim, source, locator, published, accessed, kind, limitations. Source is an HTTPS URL (including DOI resolver URLs). Scores and relationships cite evidence IDs. Empty collections explicitly mean no evidence has been assessed, not that no evidence exists.
