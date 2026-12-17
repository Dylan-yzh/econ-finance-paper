# International manuscripts in economics and finance

## Intended use

This anonymous draft illustrates how to report a hypothetical disclosure rule using synthetic values. The examples make no empirical claims. Check the target outlet’s current requirements for submissions, accepted articles and online appendices separately.

## Evidence behind the design

- The [March 2024 submission guidelines for The Journal of Finance](https://afajof.org/wp-content/uploads/JF_Submission_Guidelines.pdf) allow embedded exhibits or exhibits at the end. Section 1(e) also specifies spacing and margins. This compact reading copy uses inline exhibits, a 12-point body and fixed line spacing. Reset margins, line spacing and pagination before a journal submission.
- The [February 2017 style guide for The Journal of Finance](https://www.afajof.org/wp-content/uploads/files/policies-and-guidelines/JF_Style_-_February_2017.pdf) uses Roman table numbers and Arabic figure numbers. This draft follows those two conventions. It uses Arabic section numbers and a smaller table font for the demonstration. Check the latest editorial instructions before reusing either choice.
- [Table 3 in a 2024 Journal of Financial Economics article](https://gattonweb.uky.edu/faculty/hankins/papers/JFE_2024.pdf#page=8) identifies sample variants by column and reports fixed effects and observations below the coefficients. This published example illustrates one way to help readers compare specifications. It creates no obligation for other journals.

## Editorial checks

1. Put the economic comparison and its units in the abstract. Define an issuer-year and state the weighting rule. Use basis points for spreads and percentage points for changes in shares.
2. Label the dependent variable, clustering unit, number of clusters and interval method. Table I presents issuer-clustered standard errors in parentheses. If a new study reports test statistics, bootstrap intervals or adjusted probabilities, carry over the actual output and rewrite the note.
3. The two line styles in Figure 1 distinguish hypotheses. Figure 2 balances sequential exclusions of 36 and 24 issuers against an initial 240. The final 180 issuers contribute 1,080 issuer-years. Keep the mind map for planning unless it adds information to the paper.
4. Figure 3 normalizes 2022 to zero and places adoption in 2023 at event time 0. The open marker has no interval. The bars show pointwise uncertainty. In these constructed numbers the change between the three-year averages equals −8 bp, matching column (2). Verify the actual weights and estimands before making that comparison in a new study.
5. Check each reference against its DOI, including names, year, journal and pages. Make the reference style consistent with the outlet. Keep author identities and acknowledgments out of the blinded copy when required.

## Rebuilding the exhibits

The file paper.json expects mechanism.png, flow.png and event.png in the same directory. The event plot takes event.csv. Use these options for English labels when running the plotting script.

```text
--width-mm 160 --base=-1 --xlabel "Years relative to adoption" --ylabel "Spread change (bp)" --title "Bond spreads around adoption"
```

The remaining drawings take JSON files of the same name. Preserve the SVG files and export each manuscript figure as a 300–600 dpi PNG at its final aspect ratio. Run build_paper with an unused output name, then run check_paper against the same specification. Inspect the rendered pages for broken lines, clipped labels and page breaks. This workflow does not estimate a regression.

## Compare a target journal

Use `journal_layout` with `profile="en"`. Check years, sample size, columns and label sizes against the [journal results](../../../references/layout/report-en.md). Preserve submission fonts and spacing. Inspect a [candidate page](../../../references/layout/audit.md) before copying a caption convention.

## Visual evidence

Use the [English page review](../../../references/visual/report-en.md) to check journal-specific choices. Event estimates may stand alone or be joined for adjacent observations. Check each note for the actual statistic before setting a grouped table. The forest template accepts supplied bounds. Keep a planning outline separate from proposed mechanisms.
