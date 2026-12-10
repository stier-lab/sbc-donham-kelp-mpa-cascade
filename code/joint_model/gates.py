"""Convergence rules shared by every report (R36, 9 Dec 2026; docs/FIXES_PLAN_20261117.md).

paper(d):     a fit whose numbers are reported. R-hat < 1.1 (R39, 10 Dec; 1.01 under R36) and effective sample size > 400 for every parameter
              (Vehtari et al. 2021), divergent transitions at most 0.1% of retained draws, count always reported.
replicate(d): a shuffle, placebo, leave-one-out or simulation replicate counts toward its check. R-hat <= 1.05 and
              divergences <= 1% of retained draws (unchanged from array.slurm's validity test).
"""
PAPER_RHAT, PAPER_NEFF, PAPER_DIV_SHARE = 1.1, 400, 0.001  # R39 (10 Dec, Adrian): R-hat < 1.1
REPLICATE_RHAT, REPLICATE_DIV_SHARE = 1.05, 0.01


def kept(d):
    return d["chains"] * d["samples"] / d.get("thin", 1)


def paper(d):
    return (d["worst_rhat"] < PAPER_RHAT and d["min_neff"] > PAPER_NEFF
            and d["divergences"] <= PAPER_DIV_SHARE * kept(d))


def replicate(d):
    return d["worst_rhat"] <= REPLICATE_RHAT and d["divergences"] <= REPLICATE_DIV_SHARE * kept(d)


def detail(d):
    return f"R-hat {d['worst_rhat']:.3f}, ESS {d['min_neff']:.0f}, divergences {d['divergences']} of {kept(d):.0f}"
