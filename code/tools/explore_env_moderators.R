# Exploratory first pass: which environmental layers go with larger or smaller MPA effects (5 Dec 2026).
# Declared in docs/MODERATOR_PLAN_DRAFT_20261205.md before running. Review only; selects nothing.
# Outcomes: per-history post-protection recovery slope and before-after level change from the integrated review.
# Every response x moderator slope is written; nothing is dropped.
suppressMessages({library(data.table); library(metafor); library(ggplot2)})
root <- here::here()
out <- file.path(root, "outputs/env_moderators_20261205/first_pass"); dir.create(out, showWarnings = FALSE)
r <- fread(file.path(root, "outputs/integrated_review_20261103/model_results.csv"))[rho == 0]
r[, c("MPA", "taxon", "program", "resp") := tstrsplit(series_id, "|", fixed = TRUE)]
m <- fread(file.path(root, "outputs/env_moderators_20261205/mpa_env_summary.csv"))
m[, `:=`(sst = sst_c_all, waves = wave_hsmax_m_all, relief = relief_index_all, dem_slope = dem_slope_mean_deg_all,
         hard_share = hard_share_200m_all, log_gravity = log1p(gravity), log_area = log(Hectares),
         cohort_2003 = as.numeric(MPA_Start < 2012), log_boundary_dist = log(dist_own_mpa_boundary_m_mpa),
         relief_prot_minus_ref = relief_index_diff)]
mods <- c("sst", "waves", "relief", "dem_slope", "hard_share", "log_gravity", "log_area", "cohort_2003",
          "log_boundary_dist", "relief_prot_minus_ref")
outcomes <- list(recovery_slope = r[model == "post_trend" & term == "recovery_slope"],
                 level_change = r[model == "flat_before_after" & term == "level_change"])
z <- function(x) (x - mean(x, na.rm = TRUE)) / sd(x, na.rm = TRUE)
rows <- list()
for (o in names(outcomes)) {
  d0 <- merge(outcomes[[o]], m[, c("MPA", mods), with = FALSE], by = "MPA")
  d0[, response := paste(taxon, resp)]
  for (rsp in sort(unique(d0$response))) for (mo in mods) {
    d <- d0[response == rsp & is.finite(get(mo)) & is.finite(estimate) & is.finite(se) & se > 0]
    k <- nrow(d); nm <- uniqueN(d$MPA)
    row <- data.table(outcome = o, response = rsp, moderator = mo, k_histories = k, n_mpas = nm)
    if (nm >= 5 && sd(d[[mo]]) > 0) {
      mz <- unique(d[, .(MPA, x = get(mo))]); mz[, zx := z(x)]; d <- merge(d, mz[, .(MPA, zx)], by = "MPA")
      d[, id := seq_len(.N)]
      f <- tryCatch(suppressWarnings(rma.mv(estimate, se^2, mods = ~ zx, random = ~ 1 | MPA / id, data = d, test = "t", method = "REML")),
                    error = function(e) NULL)
      if (!is.null(f)) row[, `:=`(slope_per_sd = f$b[2], se = f$se[2], ci_low = f$ci.lb[2], ci_high = f$ci.ub[2], p = f$pval[2],
                                  pooled_intercept = f$b[1])]
      a <- d[, .(y = weighted.mean(estimate, 1 / se^2), zx = zx[1]), by = MPA]
      ct <- suppressWarnings(cor.test(a$y, a$zx, method = "spearman"))
      row[, `:=`(spearman = unname(ct$estimate), spearman_p = ct$p.value)]
    }
    rows[[length(rows) + 1]] <- row
  }
}
res <- rbindlist(rows, fill = TRUE)
res[, q_bh := p.adjust(p, "BH")]
num <- names(res)[sapply(res, is.numeric)]; res[, (num) := lapply(.SD, signif, 4), .SDcols = num]
fwrite(res, file.path(out, "moderator_grid.csv"))
res[, tstat := slope_per_sd / se]
res[, lab := ifelse(is.na(p), "", ifelse(p < 0.01, "**", ifelse(p < 0.05, "*", "")))]
g <- ggplot(res[!is.na(tstat)], aes(moderator, response, fill = pmax(pmin(tstat, 4), -4))) + geom_tile(colour = "white") +
  geom_text(aes(label = paste0(sprintf("%.1f", tstat), lab, "\n(", n_mpas, ")")), size = 2.3) +
  scale_fill_gradient2(low = "#2166ac", mid = "white", high = "#b2182b", midpoint = 0, name = "t") +
  facet_wrap(~outcome, ncol = 1) + theme_minimal(base_size = 9) +
  theme(axis.text.x = element_text(angle = 35, hjust = 1), panel.grid = element_blank()) + labs(x = NULL, y = NULL)
ggsave(file.path(out, "moderator_grid.png"), g, width = 8.5, height = 8, dpi = 200)
ggsave(file.path(out, "moderator_grid.pdf"), g, width = 8.5, height = 8)
cat("tests:", sum(!is.na(res$p)), " p<0.05:", sum(res$p < 0.05, na.rm = TRUE), " expected by chance:", round(0.05 * sum(!is.na(res$p)), 1),
    " q<0.10:", sum(res$q_bh < 0.10, na.rm = TRUE), "\n")
print(res[order(p)][1:25, .(outcome, response, moderator, k_histories, n_mpas, slope_per_sd, ci_low, ci_high, p, q_bh, spearman)])
