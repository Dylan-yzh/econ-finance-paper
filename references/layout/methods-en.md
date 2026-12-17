# Measurement protocol

[Journal results](report-en.md) · [中文方法](methods-cn.md) · [Papers](papers-en.csv) · [Journals](journals-en.csv) · [Group summaries](summary-en.json) · [Page checks](audit.csv)

## Coverage and selection

The unit is a published paper. We matched English journal names against the [2025 ABDC Journal Quality List](https://abdc.edu.au/abdc-journal-quality-list/) and checked ISSNs where available. Chinese journal entries use the entry numbers in the [2025–26 CSSCI source list](https://hdc.cczu.edu.cn/_upload/article/files/36/c0/c21600e54163bc454d5bf47bc920/6229ae8b-745b-4ebd-8453-7373c930c67f.pdf). The lists screen titles for this release. They do not imply a common quality tier or continuous coverage in earlier years.

We obtained full PDFs from journal and publisher sites and [EconStor](https://www.econstor.eu/). [OpenAlex](https://openalex.org/) helped locate published versions. This repository contains bibliographic records, links, checksums and measurements. It does not distribute source articles or either journal list. Follow the source terms when accessing a paper.

The consolidated candidate manifest contained 1,647 entries. This is not the number of network requests. First-failure exclusions were 13 for file, text or completeness checks, 437 for the journal screen, 10 for bibliographic or genre review, one for nonresearch title, two below seven pages, 59 for subject fit, 44 for journals with fewer than ten eligible papers and 81 for quotas. We retained 400 Chinese and 600 English papers in 51 journals, with 10–51 per journal. Metadata years may refer to online publication before issue assignment.

Checks covered PDF readability, title fragments in the opening two pages, language, text density, end pages and page ranges where available. We deduplicated by file SHA-256, normalized title and available DOI. A second digest of whitespace-stripped text found no duplicate among the 1,000 selected papers. Empty DOIs indicate unavailable metadata.

Access, subject fit and coverage guided selection. Within each eligible journal the order was the ascending SHA-256 of the UTF-8 string `EFP-20261217|` followed by the lowercase file digest. We took the first papers up to the quota shown in the journal CSV. Some exploratory measurements preceded final selection. These are descriptive quota samples, not preregistered probability samples. They cannot establish population shares or causal language differences.

The journal-level group `economics` covers economics, finance, econometrics and applied fields including economic geography. The `related` group covers adjacent management, population, resource and geography titles. Groups are project classifications. They do not classify every article by subject. We weight each paper equally within each language, so journals contribute different numbers of observations.

## Reading the fields

1. PDF page numbers start at one. Article lengths exclude 217 English repository covers. The first candidate page for each feature includes the cover in its numbering. Blank means undetected. A readable page has at least 100 CJK or Latin letters combined. Width and height are per-document medians in mm.
2. To estimate body layout, omit the first article page, the top 5.5% and bottom 6% of a page. Use horizontal text lines spanning 24.5–93% of page width at 7–16 pt with at least 12 Chinese characters or 21 Latin letters. After about 40% of the paper, a recognized bibliography heading ends body and label measurement. Appendices, unrecognized headings and text extraction order can affect results.
3. The longest span supplies the line font and size. Character-weighted modes give each article's body metrics. Sizes are rounded to 0.1 pt. Embedded tags retain aliases after subset prefix removal. Sixteen unreliable Chinese font tags are missing. Aliases do not prescribe an installed Word font. Baseline pitch uses the mode of consecutive same-size lines within a block with left edges less than 16 pt apart and a distance of 0.95–2.25 times the size.
4. A one-column page needs at least six lines wider than 53.5% of page width and at least as many wide lines as narrow left and right lines combined. A two-column page needs at least four lines on each side and more narrow than wide lines. A paper needs two classifiable pages. Dominance requires at least twice as many pages of one type as the other. Otherwise layout is mixed. Spanning tables can affect classification.
5. We detect line-initial numbered labels and filter common prose references. Labels are deduplicated by number and type within a paper. Translated English labels in Chinese articles are skipped. Caption sizes are within-paper medians for the label line. Regression, event and mechanism candidates come from nearby keywords. Statistics terms may occur in prose. Notes use nearby statistical vocabulary. Missing matches do not show absence.
6. The table heuristic joins vector fragments, looks for at least two aligned long rules below a table label and flags three long horizontal rules without a detected long vertical. Complex headers, adjacent or continued tables and raster images can mislead it. Use the matches to find examples, not to estimate three-rule adoption. Planning mind maps were not measured.

Missing measurements are excluded separately for each metric. Quartiles use linear interpolation. Paper counts for different features overlap. See [page checks](audit.md) and [reproduction instructions](../../research/README.md).
