# Sensitivity analyses

These analyses correspond to Supplementary Methods section 8, Supplementary
Tables 13–16 and Supplementary Figs. 2–3. Run commands and dependencies are
listed in the package-root README.

Prepared regional inputs contain 690 province-years (2000–2022). The policy
inputs contain 1,004 events and 24 downward breaks. Historical coefficients
and fitted values are comparison inputs, not observations used to refit the
alternative models.

The model analysis includes 54 configurations: eight specifications in each of
three regions and 30 leave-one-province-out runs. The 54 fitted-model repeats
in `results_verified` verify the executable entry point; they are not counted
as additional sensitivity configurations. Numerical verification compared
coefficients and fitted values and found maximum absolute differences of zero.

The policy analysis crosses five inclusive windows with two treatments of the
unresolved Inner Mongolia 2017 event. All 234 matched scenario-by-break
allocations close numerically. Allocation closure is an arithmetic requirement,
not a validation of policy eligibility or causal interpretation. Historical
denominator correction is kept separate from operating-ETS eligibility and
window changes.

One-to-one event-date matching prevents reuse of a detected step. Magnitude
comparisons are conditional on retained pairs; date tolerances are descriptive
and are not estimated break-date confidence intervals. The fitted-path outputs
compare conditional model components, rather than independently estimated
no-policy potential outcomes.

Full original policy texts and reference-article PDFs are outside this package.
The analysis does not cover independent classification/scoring validation,
upstream data construction or all robustness checks in the reference study.
See `REFERENCE_METHODS.md` and the component documentation.
