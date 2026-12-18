# Numerical verification

The [first set of estimates](results/) comprises [51 regional fits](results/run_manifest.csv) and [three additional fits without squared log GDP](results/run_manifest_no_gdp_squared.csv). The latter specification was added after comparison with the reference methods and before inspection of the estimates. The [repeat run](results_verified/run_manifest.csv) fitted all 54 configurations together using the same inputs, settings and seed.

[verify_results.py](verify_results.py) compares the selected terms, coefficients and fitted values for each model. The maximum absolute differences were zero for both coefficients and fitted values. The [comparison table](summary/repeat_comparison.csv) reports the results by fit.

The same script checks all 162 combinations of model and date tolerance by exhaustive assignment. The number of pairs and their minimum total date difference agree with the dynamic programming algorithm in [summarize_models.py](summarize_models.py). The [verification summary](summary/independent_qa.json) reports both checks.

The [input checksums](summary/input_manifest.json) cover the regional panels, province order and original estimates used for comparison. The two executions represent the same 54 model configurations.
