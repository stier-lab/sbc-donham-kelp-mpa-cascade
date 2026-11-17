# Decision figure for the single-species density review (completion plan, Phase 5).
#   Rscript code/joint_model/fig_single_species_decision.R
# Reads report CSVs written by report_single_species_decision.py and
# report_single_species_robustness.py; fits nothing.
# One faceted panel per response. Open points are ten-year effect estimates from three kinds of fit
# in which protection has no effect by construction: known-zero refits (simulated from the fitted
# model with the protection terms removed), shuffled labels (protected label dealt at random within
# each reserve and its references) and reference only (protected stations dropped, one reference
# relabelled in each reserve with at least three). Filled points and bars are the observed-data estimate and 90% interval.
# Colour is the recovery curve (random walk left, piecewise right); open points are spread sideways
# so that every fit is visible. No title, legend or caption text is drawn; the companion legend is
# outputs/joint_model_20261109/figures/legends/fig_single_species_decision_legend.md.
suppressPackageStartupMessages({library(ggplot2); library(dplyr); library(tidyr); library(readr)})
root <- here::here()
source(file.path(root, "code/joint_model/figure_setup.R"))
V <- file.path(root, "outputs/joint_model_20261109/validation")
out_dir <- file.path(root, "outputs/joint_model_20261109/figures")
dir.create(file.path(out_dir, "legends"), recursive = TRUE, showWarnings = FALSE)

taxa <- c(lob = "Spiny lobster", shp = "California sheephead", kelp = "Giant kelp (plants)")
curves <- c(rw = "Random walk", piecewise = "Piecewise")
curve_cols <- c("Random walk" = okabe_ito[["blue"]], "Piecewise" = okabe_ito[["vermilion"]])
kinds <- c(known_zero = "Known\nzero", permutation = "Shuffled\nlabels", placebo = "Reference\nonly", observed = "Observed")
lab <- function(d) mutate(d, response = factor(taxa[taxon], levels = taxa),
                          curve_lab = factor(curves[curve], levels = curves),
                          kind_lab = factor(kinds[kind], levels = kinds))
read_if <- function(path) if (file.exists(path) && file.size(path) > 5) read_csv(path, show_col_types = FALSE) else NULL

decision <- read_csv(file.path(V, "single_species_decision.csv"), show_col_types = FALSE)
observed <- decision |> filter(!is.na(e10)) |>
  transmute(taxon, curve, kind = "observed", effect = e10, low = e10_low, high = e10_high) |> lab()
known_zero <- bind_rows(
  read_csv(file.path(V, "posterior_null_refit_report/posterior_null_refit_detail.csv"), show_col_types = FALSE) |>
    filter(taxon %in% c("lob", "shp")),
  read_if(file.path(V, "kelp_plants_null_refit_report/posterior_null_refit_detail.csv"))) |>
  filter(usable) |> transmute(taxon, curve, kind = "known_zero", effect)
design <- read_if(file.path(V, "single_species_design_null_fits.csv"))
if (!is.null(design) && nrow(design)) design <- design |> filter(usable) |> transmute(taxon, curve, kind, effect)
nulls <- bind_rows(known_zero, design) |> lab()

fig_w <- 170; fig_h <- 85
layout <- calc_layout(n_cols = 3, n_rows = 1, total_w_mm = fig_w, total_h_mm = fig_h, legend_mm = 0, verbose = FALSE)
bs <- layout$base_size
dodge <- position_dodge(width = 0.8)

fig <- ggplot(nulls, aes(kind_lab, effect, colour = curve_lab, group = curve_lab)) +
  geom_hline(yintercept = 0, linewidth = 0.3, colour = "grey45") +
  geom_point(shape = 1, size = 1.1, stroke = 0.35, alpha = 0.8,
             position = ggbeeswarm::position_quasirandom(width = 0.15, dodge.width = 0.8)) +
  geom_linerange(data = observed, aes(ymin = low, ymax = high), linewidth = 0.8, position = dodge) +
  geom_point(data = observed, size = 2.2, position = dodge) +
  facet_wrap(~response, nrow = 1, drop = FALSE) +
  scale_colour_manual(values = curve_cols, drop = FALSE) +
  scale_x_discrete(drop = FALSE) +
  scale_y_continuous(labels = scales::label_number(accuracy = 0.1, style_negative = "minus")) +
  labs(x = NULL, y = "Ten-year protection effect (log units)") +
  theme_pub(bs) + theme(legend.position = "none", panel.grid.major.x = element_blank(), panel.grid.minor = element_blank(),
                         panel.spacing.x = unit(4, "mm"))

check_figure(fig, fig_w, fig_h)
ggsave(file.path(out_dir, "fig_single_species_decision.pdf"), fig, width = fig_w, height = fig_h, units = "mm", device = pdf_device())
ggsave(file.path(out_dir, "fig_single_species_decision.png"), fig, width = fig_w, height = fig_h, units = "mm", dpi = 300)
print(count(nulls, response, kind, curve_lab) |> pivot_wider(names_from = curve_lab, values_from = n), n = 30)
