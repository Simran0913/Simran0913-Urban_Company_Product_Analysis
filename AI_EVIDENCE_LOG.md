# AI Evidence Log — V13

Source: user-provided Urban_Company_120000_Reviews.csv, 120,000 rows labeled Urban Company / Google Play Store. No other sources included. Source links lead to the app listing, not individual reviews. Review IDs in the engine are hashed; basic contact redaction and removal of company replies performed. Individual source authentication and redistribution rights are not verified.

## Processing
120,000 distinct IDs, 30,771 repeated normalized texts, 35,618 distinct texts without configured research signal, 0 empty texts, 53,611 relevant distinct texts. Raw search and rating distributions retain all distinct IDs. Existing keyword classification and hypothesis / PM scores preserved. No live Gemini or other LLM run on this corpus. BM25 retrieval and deterministic summaries. Severity and intent inferred by rules. Negative-rating hypothesis matches are possible barriers, not validated causes.

## Independent quality audit
20 items sampled reproducibly from distinct texts: ten rule-included and ten rule-excluded. Human labels are blank. No precision, recall or F1 claimed. This balanced sample is not prevalence-representative. Complete the form in Trust & Limits or the CSV in backend/data; record genuine corrections with reasons and import. Do not reuse the old pilot's metrics. Inter-model agreement has not been measured.

## Bias and limitations
One public review source, self-selection and negative review bias. Silent non-returners are not observed. No actual booking histories, verified repeat status, household segment or acquisition fields. Review dates cannot substitute for booking dates. InstaHelp mentions are not anchor bookings; warranty, redo and refund outcomes are excluded from the defined repeat metric. Product feedback is distinguishable via phrase matching, not always a home-service booking. Keyword matching can miss implicit and multilingual context or misclassify positive statements. Investigate 5–6 eligible users including satisfactory non-returners and repeat users across categories, then test a separate customer-facing MVP with at least 3. Independently validate qualitative interpretations before presenting them as established findings.
