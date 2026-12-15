# SoftwareX submission package

Manuscript: *Electron Scattering Simulator: ELSEPA elastic-scattering calculations in the web browser* (Prince, Hossain, Bhowmik). The title was shortened to fit the template; change it in Editorial Manager too. Software v1.2.0, DOI 10.5281/zenodo.23761835. Submission SOFTX-S-26-02187.

`manuscript.docx` is built on the official **SoftwareX Original Software Publication Word template, version 6 (March 2026)**, and follows it: the five required sections, code metadata C1–C8, an abstract of about 100 words, 4 keywords, 6 figures embedded in the .docx, Arial throughout, left-aligned text, line numbers, and 3,134 words in Sections 1–5 (limit 4,000).

## Changes from the Google Doc version

- The validation section is now **2.3 Testing and validation**, inside Software description, because the template allows exactly five main sections.
- Tables are renumbered in order of appearance:
  - Table 1: parity cases
  - Table 2: NIST comparison
  - Table 3: run times
  - Table 4: workflow comparison
- Code metadata C9 (Zenodo) and C10 (website) were removed because template v6 has only C1–C8. The Zenodo DOI is reference [4], and the website is given in Section 2.
- The abstract is shortened to 100 words, as the template asks.
- The title is shortened to the template's "Name of your software: A SHORT title" form.
- **Impact** (Section 4) is rewritten around the template's five points: new research questions, improvement of existing research, change in daily practice, use within and outside the user group, and commercial use.
- C3 and the Conclusions now say the engine is the **2005 version** of ELSEPA, and that ELSEPA itself is not under the MIT licence.
- Keywords are cut to 4, the most the Editorial Manager form accepts: Elastic electron/positron scattering; Dirac partial-wave analysis; ELSEPA; WebAssembly.
- New Figures 5 and 6:
  - Fig. 5 is the input panel.
  - Fig. 6 is the results dashboard with the corrected angle axis.
- Figures 1, 2 and 4 are updated: 20 parity cases, plus ions, Helm nucleus, densities and muffin-tin in Fig. 2.
- The paragraphs that came out in the Gungsuh font in the Editorial Manager PDF are now in Arial.

## Upload in Editorial Manager ("Edit Submission")

| File | Item type |
|---|---|
| `manuscript.docx` | **Manuscript** (replace the old one) |
| `figures/Figure_1.png` … `Figure_6.png` | **Figure**, one each (delete all old figure files, including `fig5b_full_workbench.png`) |
| `declaration_of_interest.txt` | **Declaration of Interest**: recreate it as .docx at https://declarations.elsevier.com ("I have nothing to declare") |
| `supplementary_data.pdf` | **Supplementary Material**: 5 typeset pages (S1–S5). Editorial Manager merges supplementary files into the review PDF, and a spreadsheet came out as 27 broken pages. The .xlsx stays local as a machine-readable copy |

SoftwareX's Editorial Manager has no "Highlights" or "Graphical Abstract" item type, so don't upload `highlights.txt` or the graphical abstract. Keep them in case the editor asks for them later.

Delete the four `.svg` files uploaded as "Audio / Video". The SVGs stay in the GitHub repository (docs/figures).

### Supplementary data

`supplementary_data.pdf` (upload this) and `supplementary_data.xlsx` (local, machine-readable) contain the same data as the CSV sources below: S1 parity cases, S2 NIST per case, S3 NIST per angle, S4 run times, S5 CI output. Delete the .xlsx from Editorial Manager.

| File | Content |
|---|---|
| `table1_parity_cases.csv` | The 20 parity cases (Table 1); `reference_folder_in_validations` maps cases 1–13 to the repository's `validations/` folders |
| `table2_nist_summary.csv` | NIST SRD 64 comparison per case (Table 2) |
| `nist_comparison_by_angle.csv` | All 255 per-angle DCS values, this software vs NIST, with relative difference |
| `table3_benchmark.csv` | WebAssembly vs native gfortran run times (Table 3) |
| `ci_run_40854114170_results.txt` | Test and benchmark output of the GitHub Actions run cited as [18] |

## Also fix in Editorial Manager

- [ ] **Your name**: the corresponding-author name reads "Golam Kuadir Khan **Mohammad Danesh Science and Technology** Prince". Fix it under Update My Information (given names "Golam Kuadir Khan", family name "Prince").
- [ ] **Keywords** (the form allows 4; the manuscript uses the same 4): Elastic electron/positron scattering; Dirac partial-wave analysis; ELSEPA; WebAssembly.
- [ ] **Preprint**: tick "preprint posted" and give https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7490779 (already in the cover letter).
- [ ] **Software code**: answer Yes; the code is the GitHub repository in C2. A Code Ocean capsule is optional.
- [ ] **Rebuild the PDF** and check it: 6 figures, Tables 1–4, Arial everywhere, and your name.

## Elsewhere

- [ ] **ELSEPA licence (important).** The bundled ELSEPA (2005 version) comes from the CPC Program Library, whose licence says users may not "re-distribute the source code or executable code to a third party … without the written permission of the author". The public repository, the hosted site, and the SoftwareX fork all redistribute it. If you don't already have it, get written permission from F. Salvat (corresponding author of ELSEPA) and say so in the README and cover letter. Otherwise reviewers or the journal may raise it.
- [ ] Merge PR #11 (`Licence.txt` + ELSEPA licence note). The template says papers are returned if the repository lacks a Licence.txt.

- [x] PR #10 merged: the live app matches Fig. 6 and the repository figures match Figs. 1, 2 and 4.
- [ ] Zenodo record 23761835: set the license to MIT, list the three authors with ORCIDs, and use the title from reference [4].
- [ ] Keep the Google Doc in sync if you edit there. From now on, `manuscript.docx` is the file to submit.
