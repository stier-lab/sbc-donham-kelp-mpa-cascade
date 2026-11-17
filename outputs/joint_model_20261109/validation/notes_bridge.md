## Reading of the tables (rechecked 2026-11-13 after restoring shared reference memberships)

**1. The plain contrasts are broadly similar, but coverage matters.** The paper's annual ratios (step 2) and the
retained surveys (step 3) give lobster before-and-after changes of +1.54 and +1.44, and purple urchin changes of
−0.88 and −0.82. Sheephead's after-protection protected/reference level is +0.44 and +0.61; red urchin's after-period
slope is −0.70 and −0.84. These differences include different site and year coverage. Step 3 now uses the two Arroyo
Quemado stations in both Campus Point and Naples comparisons, as the source table specifies; it counts each physical
survey only once within a comparison. The simple pooling step does not estimate covariance between comparisons that
share a reference. The much larger gap between some Table 2 values and the joint model still involves different
estimands and pooling models.

**2. What is being estimated is what separates them.** The paper's pooled number mixes three quantities, in different
proportions for each species (step 1). They differ a lot within a species:

| Species (density) | Inside against outside, after | After minus before | Slope over after years × 10 | Paper Table 2 | Joint model at ten years |
|---|---|---|---|---|---|
| Spiny lobster | +1.13 | +1.54 | +0.75 | +1.05 | +1.75 / +1.82 |
| Sheephead | +0.44 | +0.37 | −0.10 | −0.25 | +0.20 / +0.15 |
| Purple urchin | −0.95 | −0.88 | −1.19 | −1.56 | −0.91 / −0.28 |
| Red urchin | −0.02 | −0.24 | −0.70 | −0.46 | −0.63 / −0.27 |

(Columns 2–4 from the paper's own annual ratios; joint model under the two curve assumptions.)

- **Lobster.** The paper's +1.05 is mostly the inside-against-outside level (11 of 17 histories), which mixes in sites
  where little has changed. The before-and-after histories give +1.5 in both data sets. The joint model's +1.75 is an
  effect at year ten rather than an average over the first decade, so it sits above +1.5. The gap is the estimand.
- **Purple urchin.** The paper's −1.56 is mostly the fall of the ratio over the after years (9 of 13 histories, pooled
  −1.63). A downward after-period trend is also present in the retained surveys (−1.34). The joint model gives −0.91,
  or −0.28 under the alternative curve prior; the before-and-after subset has a smaller change than the post-only subset.
- **Red urchin.** For density the paper and the joint model agree in sign and roughly in size. For biomass the paper is
  +0.57 and the joint model −0.22. Nine of the paper's 14 biomass histories are inside-against-outside levels (+0.62):
  protected sites hold larger red urchins. The trend after designation is downward (−0.39). The joint model reports the
  change, which is fewer animals (−0.63) partly offset by larger ones (+0.41).
- **Lobster biomass.** The paper has 5 histories with sizes (+0.42; PISCO −0.03, LTER +0.98). The joint model takes the
  density change from all 13 reserves (+1.75) and adds the size change from the sites that have sizes (+0.38).
- **Kelp.** The paper's 31 biomass histories are 14 Landsat (+0.75) and 17 diver (PISCO +1.00, KFM +2.14, LTER +2.08).
  The joint model's diver estimate (+0.96) and its separate canopy estimate (+0.49) are both lower than the paper's
  pooled +1.14, which is pulled up by the before-and-after KFM and LTER histories.

**3. The sheephead Table 2 value is sensitive to the pooling model.** Sheephead density is −0.25 in Table 2. Of its 20
histories, 15 are positive; their plain average is +0.39, median +0.27 and simple random-effects average +0.34.
An independent refit of the paper's exact multilevel specification gives −0.24807457, matching Table 2's −0.2480746.
With the same histories but no survey-program random intercept, the coefficient is +0.0565; with neither the program
nor MPA intercept, it is +0.2291. These are separately refitted models, so the differences cannot be added up as
component effects. The negative value is reproducible, but the contrast shows that it depends on the shared grouping
structure. See `code/joint_model/table2_reproduction.R` and `validation/table2_sheephead_reproduction.csv`.
