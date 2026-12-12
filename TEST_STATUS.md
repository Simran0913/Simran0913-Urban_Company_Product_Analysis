# V13 accuracy review

The seven HTML files, CSS, page names, navigation order, launch scripts and domain settings match the uploaded V13. The original ten hypotheses, six MVP mappings, theme formula, PM weights and 85/15 solution formula remain in place. The original one- and two-star condition still determines which matching texts are possible barriers. No model was replaced or trained.

## Reconciliation

All 120,000 review IDs, texts, dates, sources and ratings were compared against the uploaded SQLite store. The raw file still contains 30,771 repeated texts and zero empty texts. There are 35,618 unmatched texts and 53,611 retained texts. Repeated wording is counted once for research. The original audit sample remains unlabeled.

| Measure | Uploaded V13 | Corrected V13 |
|---|---:|---:|
| Raw records | 120,000 | 120,000 |
| Analyzed texts | 53,162 | 53,611 |
| Known resolution | 325 | 867 |
| Explicit unresolved | 255 | 605 |
| H1 Need recognition · possible barriers | 28 | 28 |
| H2 Category awareness · possible barriers | 176 | 121 |
| H3 Provider habit · possible barriers | 119 | 326 |
| H4 Trust and predictability · possible barriers | 4,329 | 4,329 |
| H5 Booking friction · possible barriers | 10,050 | 10,171 |
| H6 Mental load · possible barriers | 467 | 7 |
| H7 Perceived value · possible barriers | 4,195 | 4,724 |
| H8 Post-service disconnect · possible barriers | 388 | 388 |
| H9 Service availability · possible barriers | 1,537 | 1,537 |
| H10 No genuine need · possible barriers | 82 | 66 |

## What changed

- Household scheduling requires contextual wording. A busy phone, provider, generic weekend reference or two functioning appliances alone no longer qualify. The seven low-rated H6 matches remain candidates for review. With this small evidence base the Weekend Planner score is particularly sensitive to its original feasibility assumption.
- Price inflections, known local providers, explicit non-need, provider postponements, negated failures and common refund outcomes now receive more consistent treatment. The same rules run in Live Test and in preparation of the study. Matching is still heuristic and can miss subtle or multilingual phrasing.
- Assistant answers for score comparisons, H6 and 90-day questions use the existing reports and relevant source records. Unknown outcomes stay unknown. Text search uses the actual review words.
- Select the second number in the existing hypothesis table to inspect only the one- and two-star matches. Inspect still opens all mentions. CSV export follows the active filters. The audit preview and label importer now use the prediction field, with earlier submitted decisions preserved across partial imports.
- The public demo has the same seven pages. Its examples and downloadable rows are synthetic. Only the private browser can retrieve actual reviews.

## Tests

35 backend tests and seven page checks passed. The seven H6 barrier texts also matched the seven CSV rows. See verification/backend_test_results.txt and verification/browser_test_results.txt. The browser checks used Chromium against the running local frontend and FastAPI server on Linux. Windows launchers were preserved and were not run on Windows.
