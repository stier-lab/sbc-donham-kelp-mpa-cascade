# figure_setup.R — shared helpers for the pub-figure-pipeline skill
#
# Source this at the top of EVERY figure script:
#   source("~/.claude/skills/pub-figure-pipeline/R/figure_setup.R")
# or, preferred, copy it into the project once and source the project copy:
#   source(here::here("R", "figure_setup.R"))
#
# This file is the single source of truth for theme_pub(), calc_layout(),
# check_figure(), write_figure_legend(), audit_figure_consistency(), and the
# shared palettes/constants. The listings inside SKILL.md are reference copies
# for reading — they are NOT meant to be retyped into a project.
#
# Design philosophy: text size is driven by PANEL width (legibility depends on
# the panel a reader looks at, not on the sheet the panel is printed on), so
# calc_layout() is the canonical source of base_size and companion constants.

suppressWarnings(suppressMessages({
  library(ggplot2)
}))

# ---- Palettes ---------------------------------------------------------------

#' Okabe-Ito qualitative palette (colourblind-safe, 7 hues)
#'
#' The house default for any nominal grouping variable. Use the named accessors
#' below rather than pasting hex strings into scripts — audit_figure_consistency()
#' flags hardcoded hex.
okabe_ito <- c(
  orange       = "#E69F00",  # warm anchor
  sky_blue     = "#56B4E9",  # cool contrast
  bluish_green = "#009E73",  # nature / ecology
  yellow       = "#F0E442",  # use sparingly (low contrast on white)
  blue         = "#0072B2",  # strongest visual weight
  vermilion    = "#D55E00",  # alarm / highlight
  purple       = "#CC79A7"   # soft accent
)

#' Muted grey for context/background series
#'
#' Pair with ONE saturated accent when the story is "this series, not those".
grey_context <- c("#B0B0B0", "#C8C8C8", "#D8D8D8")

#' Ecological context palettes
ocean_pal   <- c("#08306B", "#2171B5", "#6BAED6", "#C6DBEF")  # deep -> shallow
habitat_pal <- c("#E69F00", "#009E73", "#0072B2", "#CC79A7")
era_pal     <- c("#56B4E9", "#D55E00", "#009E73")             # before/during/after

# ---- Shared geometry constants ----------------------------------------------
# Defaults for a ~75-155 mm panel. calc_layout() returns panel-specific values;
# prefer those when a figure has unusually narrow panels.

pt_size      <- 1.5   # default geom_point() size
line_width   <- 0.6   # default geom_line() linewidth
ribbon_alpha <- 0.2   # default confidence ribbon alpha

# ---- Journal dimension specs (mm) -------------------------------------------

journal_dims <- list(
  nature   = list(single = 89, double = 183, max_h = 247),
  science  = list(single = 55, double = 174, max_h = 230),
  ecology  = list(single = 80, double = 169, max_h = 230),
  pnas     = list(single = 87, double = 178, max_h = 230),
  default  = list(single = 80, double = 170, max_h = 230)
)

# ---- theme_pub() ------------------------------------------------------------

#' Publication theme — the single canonical definition
#'
#' All text sizes are RELATIVE to base_size: axis titles = base, tick labels =
#' base - 2, strip text = base - 1, legend text = base - 2, panel tags = base + 1.
#' Never override these with absolute pt values in a figure script; change
#' base_size instead (get it from calc_layout()).
#'
#' @param base_size Base font size in points. Get this from calc_layout(), which
#'   derives it from PANEL width. Do not key it to the figure width by hand.
#' @param base_family Font family. On macOS prefer "Helvetica Neue" over
#'   "Helvetica" — cairo_pdf renders macOS TrueType Helvetica with tight tracking
#'   that reads as "squished" in the PDF while the PNG looks fine.
#' @param margin_mm Outer plot margin in mm, applied to all four sides. The
#'   default (10 mm) is the SINGLE-PANEL / outermost-figure value. Inside a
#'   patchwork, override per panel with a smaller value — see calc_layout() and
#'   the "Whitespace and panel spacing" section of SKILL.md.
theme_pub <- function(base_size = 10, base_family = "", margin_mm = 10) {
  theme_minimal(base_size = base_size, base_family = base_family) %+replace%
    theme(
      # Axes — level 2 hierarchy
      axis.title = element_text(size = base_size, colour = "black"),
      axis.text  = element_text(size = base_size - 2, colour = "grey30"),
      axis.ticks = element_line(colour = "grey50", linewidth = 0.3),
      axis.line  = element_line(colour = "grey30", linewidth = 0.3),

      # Grid — barely visible, structural only
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "grey92", linewidth = 0.25),

      # Canvas — white. A warm off-white prints as a faint grey box in a journal
      # and reviewers read it as an artefact. Editorial canvases live in the
      # information-is-beautiful skill (theme_iib()), not here.
      panel.background = element_rect(fill = "white", colour = NA),
      plot.background  = element_rect(fill = "white", colour = NA),

      # Strips — level 3 hierarchy
      strip.text = element_text(size = base_size - 1, face = "bold",
                                hjust = 0, margin = margin(b = 4)),
      strip.background = element_blank(),

      # Adrian's standing artwork defaults: prose and decoding keys stay outside.
      plot.title = element_blank(), plot.subtitle = element_blank(),
      plot.caption = element_blank(), legend.position = "none",
      legend.box      = "horizontal",
      legend.key.size = unit(4, "mm"),
      legend.text     = element_text(size = base_size - 2),
      legend.title    = element_blank(),

      # Outer margin — generous, to prevent clipping at the sheet edge
      plot.margin = margin(margin_mm, margin_mm, margin_mm, margin_mm, "mm"),

      # Tags — level 1 hierarchy (most prominent)
      plot.tag = element_text(size = base_size + 1, face = "bold"),
      plot.tag.position = "topleft"
    )
}

# ---- calc_layout() ----------------------------------------------------------

#' Derive base_size and companion constants from PANEL width
#'
#' CANONICAL. Run this BEFORE writing any ggplot code. base_size is keyed to the
#' width of a single panel, not to the figure width, because legibility depends
#' on the panel the reader looks at. Any figure-width table elsewhere in the
#' skill is a derived convenience; where they disagree, this function wins.
#'
#' When panels in one figure differ in width (e.g. a full-width panel over two
#' half-width panels), size the whole figure from the NARROWEST panel.
#'
#' @param n_cols,n_rows Panel grid dimensions.
#' @param total_w_mm,total_h_mm Final figure dimensions passed to ggsave().
#' @param outer_mm Outer margin per side (mm). Default 8.
#' @param gap_mm Gap between adjacent panels (mm). This is the SUM of the two
#'   facing per-panel margins; calc_layout() returns panel_margin_mm = gap/2.
#' @param legend_mm Vertical space reserved for a collected bottom legend (mm).
#'   Set to 0 when direct-labelling.
#' @return A list of panel_w, panel_h, base_size, pt_size, line_width,
#'   panel_margin_mm, outer_mm.
calc_layout <- function(n_cols, n_rows, total_w_mm, total_h_mm,
                        outer_mm = 8, gap_mm = 6, legend_mm = 12,
                        verbose = TRUE) {
  panel_w <- (total_w_mm - 2 * outer_mm - (n_cols - 1) * gap_mm) / n_cols
  panel_h <- (total_h_mm - 2 * outer_mm - (n_rows - 1) * gap_mm - legend_mm) / n_rows

  # base_size ladder, keyed to panel width (mm). Note that a single-column panel
  # (~73 mm) and half of a double-column figure (~74 mm) are the SAME width, so
  # they take the same base_size — this is the point of sizing from the panel
  # rather than the sheet.
  base_size <- if (panel_w < 50) 8 else if (panel_w < 80) 9 else 10
  pt_size   <- if (panel_w < 50) 1.0 else 1.5
  line_w    <- if (panel_w < 50) 0.4 else 0.6

  if (verbose) {
    cat(sprintf(
      paste0("Panel size: %.0f x %.0f mm\nbase_size: %d\npt_size: %.1f\n",
             "line_width: %.1f\nper-panel plot.margin: %.1f mm ",
             "(=> %.0f mm between panels)\n"),
      panel_w, panel_h, base_size, pt_size, line_w, gap_mm / 2, gap_mm
    ))
    if (panel_w < 35) {
      warning("panel_w < 35 mm — too many columns. Reduce n_cols or use coord_flip().",
              call. = FALSE)
    }
    if (panel_h <= 0) {
      warning("panel_h <= 0 — the figure is too short for this many rows.", call. = FALSE)
    }
  }

  invisible(list(panel_w = panel_w, panel_h = panel_h, base_size = base_size,
                 pt_size = pt_size, line_width = line_w,
                 panel_margin_mm = gap_mm / 2, outer_mm = outer_mm))
}

# ---- check_figure() ---------------------------------------------------------

#' Programmatic pre-export checks
#'
#' Catches dimension violations, likely label overlap, in-panel legends and
#' default ggplot2 themes BEFORE you look at the render. Does NOT replace visual
#' inspection — always still run Steps 2-4 of the iteration protocol.
#'
#' @param plot_obj A ggplot (or patchwork) object.
#' @param fig_w,fig_h Figure dimensions in mm, as passed to ggsave().
#' @param journal_max_h Journal maximum figure height in mm.
#' @return Character vector of issues (invisibly); empty if all checks pass.
check_figure <- function(plot_obj, fig_w, fig_h, journal_max_h = 230) {
  issues <- character(0)

  # 1. Dimension checks
  if (fig_h > journal_max_h) {
    issues <- c(issues, sprintf("Height %gmm exceeds journal max %gmm", fig_h, journal_max_h))
  } else if (fig_h > journal_max_h - 15) {
    issues <- c(issues, sprintf(
      "Height %gmm leaves <15mm for the caption — consider reducing", fig_h))
  }

  # 2. Label-density heuristic: how many x-axis breaks per mm of figure width
  tryCatch({
    built <- ggplot2::ggplot_build(plot_obj)
    pp <- built$layout$panel_params[[1]]
    labs_x <- if (!is.null(pp$x)) pp$x$get_labels() else pp$x.labels
    labs_x <- labs_x[!is.na(labs_x)]
    if (length(labs_x) > 0 && (fig_w / length(labs_x)) < 8) {
      issues <- c(issues, sprintf(
        paste0("%d x-axis labels across %gmm — likely overlapping. Use ",
               "guide_axis(angle = 45), scales::label_wrap(), or fewer breaks."),
        length(labs_x), fig_w))
    }
  }, error = function(e) NULL)

  # 3. Legend inside the panel
  lp <- tryCatch(plot_obj$theme$legend.position, error = function(e) NULL)
  if (!is.null(lp) && is.numeric(lp)) {
    issues <- c(issues,
                "legend.position is numeric c(x, y) — it will overlap data. Use 'bottom'.")
  }

  # 4. Default grey ggplot2 theme
  bg <- tryCatch(plot_obj$theme$panel.background, error = function(e) NULL)
  if (!is.null(bg) && inherits(bg, "element_rect") && !is.null(bg$fill) &&
      identical(bg$fill, "grey92")) {
    issues <- c(issues, "Using the default grey ggplot2 theme — apply theme_pub().")
  }

  # 5. In-figure title/subtitle (journal register forbids these)
  for (slot in c("title", "subtitle")) {
    val <- tryCatch(plot_obj$labels[[slot]], error = function(e) NULL)
    if (!is.null(val) && nzchar(val)) {
      issues <- c(issues, sprintf(
        paste0("labs(%s) is set — journal figures carry no in-figure %s. Move the ",
               "finding into the legend, or switch to theme_iib() for a talk figure."),
        slot, slot))
    }
  }

  if (length(issues) == 0) {
    message("check_figure: all checks passed")
  } else {
    message("check_figure: ISSUES FOUND")
    message(paste0("  - ", issues, collapse = "\n"))
  }
  invisible(issues)
}

# ---- write_figure_legend() --------------------------------------------------

#' Write a companion legend markdown file for a figure
#'
#' Call at the end of EVERY figure script. The file auto-updates on every run, so
#' the manuscript caption never drifts from the rendered figure. For the legend
#' PROSE (declarative take-home title, stand-alone ingredient checklist) follow
#' the `write-figure-legend` skill.
#'
#' @param fig_num Figure number as a string, e.g. "01" or "S1".
#' @param fig_title Declarative take-home sentence.
#' @param panels Named list of panel descriptions, e.g. list(A = "...", B = "...").
#'   Omit for single-panel figures.
#' @param aesthetics List with optional elements colors (named vector), shapes,
#'   lines, other.
#' @param out_dir Directory for the legend file.
write_figure_legend <- function(fig_num, fig_title, panels = NULL,
                                aesthetics = list(),
                                out_dir = file.path("figures", "legends")) {
  dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)

  panel_lines <- if (!is.null(panels) && length(panels)) {
    paste0("(**", names(panels), "**) ", unlist(panels), collapse = "\n")
  } else {
    ""
  }

  aes_lines <- character(0)
  if (!is.null(aesthetics$colors)) {
    aes_lines <- c(aes_lines, paste0(
      "**Colours:** ",
      paste0(names(aesthetics$colors), " = ", aesthetics$colors, collapse = ", ")))
  }
  if (!is.null(aesthetics$shapes)) {
    aes_lines <- c(aes_lines, paste0("**Shapes:** ", aesthetics$shapes))
  }
  if (!is.null(aesthetics$lines)) {
    aes_lines <- c(aes_lines, paste0("**Lines:** ", aesthetics$lines))
  }
  if (!is.null(aesthetics$other)) {
    aes_lines <- c(aes_lines, aesthetics$other)
  }

  legend_text <- paste0(
    "## Figure ", fig_num, ": ", fig_title, "\n\n",
    if (nzchar(panel_lines)) paste0(panel_lines, "\n\n") else "",
    if (length(aes_lines)) paste0(paste(aes_lines, collapse = "\n"), "\n\n") else "",
    "*Auto-generated by the fig", fig_num, " script on ", Sys.Date(), "*\n"
  )

  out_file <- file.path(out_dir, paste0("fig", fig_num, "_legend.md"))
  writeLines(legend_text, out_file)
  message("Legend written: ", out_file)
  invisible(out_file)
}

# ---- audit_figure_consistency() ---------------------------------------------

#' Audit a directory of figure scripts for cross-figure consistency
#'
#' Run after rendering all figures for a manuscript. Checks that every figure
#' script:
#'   - sources figure_setup.R (shared theme + palettes)
#'   - uses theme_pub() rather than a raw theme_minimal()/theme_bw()
#'   - passes explicit width AND height to every ggsave()
#'   - calls write_figure_legend(), and that the legend file actually exists
#'   - uses shared palette variables rather than hardcoded hex colours
#'   - uses one base_size across the paper (figures should read as a family)
#'
#' @param script_dir Directory holding the figXX_*.R scripts.
#' @param fig_dir Directory holding rendered figures (legends/ lives inside it).
#' @param pattern Regex matching figure scripts.
#' @param palette_vars Names that count as a shared palette variable.
#' @return Character vector of issues (invisibly); empty if all checks pass.
audit_figure_consistency <- function(script_dir = "R",
                                     fig_dir = "figures",
                                     pattern = "^fig[S0-9][0-9]*_.*\\.R$",
                                     palette_vars = c("okabe_ito", "grey_context",
                                                      "ocean_pal", "habitat_pal",
                                                      "era_pal", "era_colors",
                                                      "group_colors")) {
  scripts <- list.files(script_dir, pattern = pattern, full.names = TRUE)
  if (length(scripts) == 0) {
    message("audit_figure_consistency: no figure scripts matched '", pattern,
            "' in ", script_dir)
    return(invisible(character(0)))
  }

  message("=== Cross-figure consistency audit (", length(scripts), " scripts) ===")
  issues <- character(0)
  base_sizes <- list()

  palette_re <- paste0("\\b(", paste(palette_vars, collapse = "|"), ")\\b|_pal\\b")

  for (script in scripts) {
    nm   <- basename(script)
    code <- readLines(script, warn = FALSE)
    # Ignore comments so a commented-out example never satisfies a check.
    # Quoted hex colours start with '#' too, so shield them from the stripper.
    live <- gsub('"#([0-9A-Fa-f]{6})"', '"HEXCOLOUR\\1"', code)
    live <- sub("#.*$", "", live)
    live <- gsub('"HEXCOLOUR([0-9A-Fa-f]{6})"', '"#\\1"', live)
    blob <- paste(live, collapse = "\n")

    if (!grepl("figure_setup", blob)) {
      issues <- c(issues, paste0(nm, ": missing source(.../figure_setup.R)"))
    }
    if (!grepl("theme_pub", blob)) {
      issues <- c(issues, paste0(nm, ": not using theme_pub()"))
    }
    if (!grepl("write_figure_legend", blob)) {
      issues <- c(issues, paste0(nm, ": missing write_figure_legend() call"))
    }

    # ggsave() must carry explicit width AND height
    if (grepl("ggsave", blob)) {
      calls <- grep("ggsave", live, value = TRUE)
      # ggsave args frequently wrap across lines; test the 4 lines following each call
      idx <- grep("ggsave", live)
      windows <- vapply(idx, function(i) {
        paste(live[i:min(i + 4, length(live))], collapse = " ")
      }, character(1))
      bad <- !grepl("width\\s*=", windows) | !grepl("height\\s*=", windows)
      if (any(bad)) {
        issues <- c(issues, paste0(
          nm, ": ", sum(bad), " ggsave() call(s) missing explicit width/height"))
      }
    }

    # Hardcoded hex where no shared palette variable is in play
    hex_hits <- grep('"#[0-9A-Fa-f]{6}"', live, value = TRUE)
    if (length(hex_hits) > 0 && !grepl(palette_re, blob)) {
      issues <- c(issues, paste0(
        nm, ": ", length(hex_hits),
        " hardcoded hex colour(s) and no shared palette variable — ",
        "use okabe_ito or a named project palette"))
    }

    # base_size consistency across the paper
    bs <- regmatches(blob, gregexpr("base_size\\s*=\\s*([0-9.]+)", blob))[[1]]
    if (length(bs)) {
      base_sizes[[nm]] <- unique(gsub("[^0-9.]", "", bs))
    }
  }

  # Legend files must exist for every figure
  legend_dir <- file.path(fig_dir, "legends")
  for (script in scripts) {
    num <- sub("^fig([S0-9][0-9]*)_.*$", "\\1", basename(script))
    lf  <- file.path(legend_dir, paste0("fig", num, "_legend.md"))
    if (!file.exists(lf)) {
      issues <- c(issues, paste0("fig", num, ": missing legend file at ", lf))
    }
  }

  # A paper should not mix base sizes without reason
  all_bs <- unique(unlist(base_sizes))
  if (length(all_bs) > 1) {
    issues <- c(issues, paste0(
      "base_size differs across figures (", paste(sort(all_bs), collapse = ", "),
      ") — figures in one paper should read as a family. Justify or unify."))
  }

  if (length(issues) == 0) {
    message("All figures pass consistency checks.")
  } else {
    message("ISSUES FOUND:")
    message(paste0("  - ", issues, collapse = "\n"))
  }
  invisible(issues)
}

# ---- Export device helper ---------------------------------------------------

#' Safe PDF device (cairo_pdf when available, base pdf otherwise)
pdf_device <- function() if (capabilities("cairo")) grDevices::cairo_pdf else "pdf"
