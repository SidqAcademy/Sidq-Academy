# Python API

`checklist.missing_documents(required, available)` returns missing generic document identifiers. Both inputs are lists of nonempty strings.

`workflow.plan(tasks)` returns dependency-ordered task IDs from a mapping of IDs to dependency lists. Cycles and missing dependencies are errors.

`matching.shortlist(programs, budget, currency, level)` returns programs with known annual tuition within the budget, in the specified currency and level. No conversion or admission prediction is performed.

All functions run locally. Use synthetic data in public examples.
