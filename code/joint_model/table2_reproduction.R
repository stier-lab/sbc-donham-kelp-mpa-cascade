# Independent check of the current paper's Table 2 density calculation.
# Reads frozen inputs and writes only to the joint-model review folder.
suppressPackageStartupMessages(library(metafor))
x <- read.csv("data/sumstats_final.csv")
x$Taxa <- factor(x$Taxa)
x$Source <- factor(x$Source)
x$vi <- as.numeric(x$SE)^2
x <- subset(x, Resp == "Den" & is.finite(vi))
fit <- function(random = NULL) {
  args <- list(yi = x$Mean, V = x$vi, mods = ~ Taxa - 1, data = x,
               method = "REML", test = "t")
  if (!is.null(random)) args$random <- random
  suppressWarnings(do.call(rma.mv, args))
}
models <- list(
  paper = fit(list(~ 1 | MPA, ~ 1 | Source)),
  mpa_only = fit(list(~ 1 | MPA)),
  source_only = fit(list(~ 1 | Source)),
  neither = fit()
)
row <- "TaxaS. pulcher"
out <- data.frame(model = names(models), estimate = vapply(models, function(m) as.numeric(coef(m)[row]), numeric(1)),
                  se = vapply(models, function(m) as.numeric(m$se[match(row, names(coef(m)))]), numeric(1)))
t2 <- read.csv("tables/table_02_meta_analysis.csv")
target <- subset(t2, Taxa == "S. pulcher" & Response == "Density")$Estimate
stopifnot(length(target) == 1L, abs(out$estimate[1] - target) < 0.005)
path <- "outputs/joint_model_20261109/validation/table2_sheephead_reproduction.csv"
write.csv(out, path, row.names = FALSE)
print(out)
cat("Paper table target:", target, "\n")
