# Shared PISCO reference stations in the joint model

The source table uses each physical Arroyo Quemado station as a reference for both Campus Point and Naples. The model counts each physical survey unit once, but stores one home MPA for that station. Both MPAs have a 2012 designation year and the same proposed model region. With the current default model, the reference station's home MPA does not enter its protection term, so changing only that label would not repair or change the current fit. The records still contribute to the regional and station time series. The second membership is lost from comparison-specific coverage reporting. The optional MPA-cluster drift now assigns half of each shared station's local trend to each comparison, while keeping its observations unique. Earlier local-drift sensitivity results used one home MPA and are superseded for this detail. The old station-label shuffle does not preserve these shared memberships.

Physical shared stations: 2. Taxon–station–MPA membership rows: 20.

| Physical station | MPAs | Distinct zone sets |
|---|---|---|
| PISCO|ARROYO_QUEMADO_E | Campus Point SMCA, Naples SMCA | Campus Point SMCA: INNER;MID;OUTER; Naples SMCA: INNER;OUTER |
| PISCO|ARROYO_QUEMADO_W | Campus Point SMCA, Naples SMCA | Campus Point SMCA: INNER;MID;OUTER; Naples SMCA: INNER;OUTER |

The two comparisons retain different depth-zone subsets in the source table. A future comparison-level prediction must honor those subsets while treating a repeated physical survey unit as one observation. The existing label-shuffle check does not preserve this graph and is not a valid known-zero calibration test. Keep its result as a diagnostic, not a causal randomization p-value.

Detail: `outputs/joint_model_20261109/validation/shared_reference_memberships.csv`. Rebuild: `python3 code/joint_model/audit_shared_references.py`. No paper input or researcher exclusion was changed.
