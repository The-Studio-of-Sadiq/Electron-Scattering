"""Supplementary data for the revised manuscript: update the CSVs from a CI run and typeset them as one PDF.

Usage: python make_supp.py <run id>
Writes ../supplementary_data/*.csv, ../supplementary_data/ci_run_<id>_results.txt and ../supplementary_data.pdf
(the PDF is printed with headless Microsoft Edge).
"""
import csv, html, os, re, subprocess, sys

run_id = sys.argv[1]
SUP = os.path.join("..", "supplementary_data")
repo = r"..\..\Electron-Scattering"
log = subprocess.run(["gh", "run", "view", run_id, "--log"], cwd=repo, capture_output=True, text=True, encoding="utf-8").stdout
lines = [re.sub(r"^[^\t]*\t[^\t]*\t\S+ ", "", l).rstrip() for l in log.splitlines()]

# CI test output: the PASS/FAIL lines and benchmark tables of every test step
keep = [l for l in lines if re.match(r"(PASS|FAIL|All checks|\||Machine:|Browser:|Platform:|Median of)", l)]
for f in os.listdir(SUP):
    if f.startswith("ci_run_") and f.endswith("_results.txt"):
        os.remove(os.path.join(SUP, f))
log_name = f"ci_run_{run_id}_results.txt"
open(os.path.join(SUP, log_name), "w", encoding="utf-8").write("\n".join(keep) + "\n")

# Table 1: ELSEPA 2021 values (sigma_el from the reference tables / native runs of version 2.0.0);
# values compared are taken from the CI log (WebAssembly vs native gfortran).
def vals(name):
    return sum(int(re.search(r"(\d+) values", l).group(1)) for l in lines
               if l.startswith("PASS") and name in l and "[wasm vs gfortran" in l)
T1 = [
    ["1", "T1-4", "H", "e-", "1 keV", "FM exchange", "0.102034", "validation T1-4"],
    ["2", "T4-6", "Cu", "e-", "1 keV", "FM exchange", "4.87794", "validation T4-6"],
    ["3", "T7-9", "Cu", "e-", "100 keV", "FM exchange", "0.210750", "validation T7-9"],
    ["4", "T10-12", "Au", "e-", "1 keV", "FM exchange", "8.94335", "validation T10-12"],
    ["5", "T13-15", "Au", "e-", "100 keV", "FM exchange", "0.747618", "validation T13-15"],
    ["6", "T16", "Cu", "e+", "1 keV", "No exchange", "4.12546", "validation T16"],
    ["7", "T17", "Cu", "e+", "100 keV", "No exchange", "0.205941", "validation T17"],
    ["8", "T18", "Au", "e-", "1 keV", "FM; Buckingham, alpha = 36 a0^3 (app-built deck)", "9.50614", "app: Au e- 1 keV Buckingham"],
    ["9", "T19", "Hg", "e-", "1 keV", "FM; Buckingham, alpha = 33.9 a0^3 (app-built deck)", "9.82447", "app: Hg e- 1 keV Buckingham"],
    ["10", "T20", "Cu", "e+", "500 eV", "Buckingham, alpha = 42.5 a0^3 (app-built deck)", "4.88820", "app: Cu e+ 500 eV Buckingham"],
    ["11", "T21", "Au", "e-", "1 keV", "FM; LDA absorption (app-built deck)", "8.02280", "app: Au e- 1 keV absorption"],
    ["12", "T22", "Hg", "e-", "100 eV and 1 keV", "Official ELSEPA 2021 example: LDA polarization and absorption", "31.8004; 8.83729", "official: Hg e- 100 eV"],
    ["13", "T23", "H2O", "e-", "500 eV", "Official ELSCATM 2021 example (molecule; Buckingham polarization, LDA absorption)", "4.86247 (coherent)", "official: H2O e- 500 eV"],
    ["14", "", "Au+ (q = 1)", "e-", "1 keV", "FM; positive ion", "43.4776 (theta > 0.5 deg)", "app: Au+ e- 1 keV"],
    ["15", "", "Cu", "e-", "1 keV", "FM; muffin-tin (solid)", "4.11235", "app: Cu e- 1 keV muffin-tin"],
    ["16", "", "Hg", "e-", "100 eV", "FM; LDA polarization", "37.1270", "app: Hg e- 100 eV LDA polarization"],
    ["17", "", "Au", "e-", "100 keV", "FM; Helm nucleus", "0.747618", "app: Au e- 100 keV Helm nucleus"],
    ["18", "", "Au", "e-", "1 keV", "FM; TFD density", "11.2108", "app: Au e- 1 keV TFD density"],
    ["19", "", "Au", "e-", "1 keV", "FM; DHFS density", "8.00173", "app: Au e- 1 keV DHFS density"],
    ["20", "", "Au", "e-", "1 keV", "FM; TFM density", "13.5487", "app: Au e- 1 keV TFM density"],
    ["21", "", "Au", "e-", "1 keV", "FM; user-supplied density (gold's Dirac-Fock table as a user file)", "8.94335", "user-supplied density (z_079.den"],
]
with open(os.path.join(SUP, "table1_parity_cases.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["case", "reference_folder_in_validations", "target", "projectile", "energy", "model_options", "sigma_el_a0^2", "values_compared_with_native", "result"])
    for r in T1:
        n = vals(r[7])
        assert n > 0, r
        w.writerow(r[:7] + [n, "pass"])

# Table 2: NIST comparison recomputed with the ELSEPA 2021 output (identical to the 2005 values)
import shutil
for a, b in (("table2_nist_summary_2021.csv", "table2_nist_summary.csv"), ("nist_comparison_by_angle_2021.csv", "nist_comparison_by_angle.csv")):
    if os.path.exists(os.path.join(SUP, a)):
        shutil.move(os.path.join(SUP, a), os.path.join(SUP, b))

# Table 3: native gfortran vs WebAssembly in the browser, same runner
def ms(t):
    v, u = t.split()
    return float(v) * (1000 if u == "s" else 1)
native, browser, node = {}, {}, {}
for l in lines:
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) == 4 and re.search(r"\d m?s$", c[2]) and c[0] != "Case":
        native[c[0]] = ms(c[2])
        node[c[0]] = ms(c[1])
    elif len(c) == 2 and re.search(r"\d m?s$", c[1]) and c[0] != "Case":
        browser[c[0]] = ms(c[1])
with open(os.path.join(SUP, "table3_benchmark.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["case", "native_gfortran_ms", "webassembly_browser_ms", "ratio_browser_over_native", "webassembly_nodejs_ms", "ratio_nodejs_over_native"])
    for case, n in native.items():
        w.writerow([case, round(n), round(browser[case]), f"{browser[case] / n:.2f}", round(node[case]), f"{node[case] / n:.2f}"])
machine = next((l for l in lines if l.startswith("Machine:")), "")
browser_name = next((re.sub(r"\s*\(.*", "", l.split("Browser:")[1]).strip() for l in lines if l.startswith("Browser:")), "")

# ---- typeset
E = html.escape
def table(fname, headers):
    rs = list(csv.reader(open(os.path.join(SUP, fname), encoding="utf-8")))[1:]
    return ("<table><thead><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{E(x)}</td>" for x in r) + "</tr>" for r in rs) + "</tbody></table>")

parts = [
    "<h1>Supplementary data</h1>",
    "<p class='sub'><b>Electron Scattering Simulator: ELSEPA elastic-scattering calculations in the web browser</b><br>"
    "G.K.K. Prince, M.M. Hossain, P. Bhowmik. Software version 2.0.0 (ELSEPA 2021).</p>",
    f"<p>This file contains the data behind Tables 1–3 of the article, the per-angle comparison with NIST SRD 64, and the test output of "
    f"GitHub Actions run {run_id} (reference [18]). S1: parity test cases. S2: NIST comparison per case. S3: NIST comparison per angle. "
    "S4: run times. S5: CI test output.</p>",
    "<h2>S1. Parity test cases (Table 1)</h2><p class='cap'>WebAssembly engine compared with native gfortran ELSEPA and, for cases 1–13, with the stored "
    "reference tables in the repository folder given. σ<sub>el</sub>: total elastic cross section printed by ELSEPA (case 13: coherent cross section of the molecule; case 14: computed and integrated only over θ &gt; 0.5°, the minimum angle chosen by ELSEPA 2021 for this ion). "
    "Values compared: printed numbers compared between the WebAssembly engine and native ELSEPA (relative tolerance 10<sup>−5</sup>). Every case passed.</p>",
    table("table1_parity_cases.csv", ["Case", "Reference folder", "Target", "Projectile", "Energy", "Model options", "σ<sub>el</sub> (a<sub>0</sub><sup>2</sup>)", "Values compared", "Result"]),
    "<h2>S2. Comparison with NIST SRD 64 per case (Table 2)</h2><p class='cap'>Electrons, Furness–McCarthy exchange. DCS differences are relative, "
    "over every 10° (every 1° for Au at 1 keV). NIST values retrieved 29 October 2026; this software’s values are from ELSEPA 2021 (version 2.0.0).</p>",
    table("table2_nist_summary.csv", ["Target", "Energy", "σ<sub>el</sub>, this software (a<sub>0</sub><sup>2</sup>)", "σ<sub>el</sub>, NIST (a<sub>0</sub><sup>2</sup>)",
                                      "Difference in σ<sub>el</sub> (%)", "Angles compared", "Max. |DCS difference| (%)", "Mean |DCS difference| (%)"]),
    "<h2>S3. Comparison with NIST SRD 64 per angle</h2><p class='cap'>DCS of this software and of NIST SRD 64 at each compared angle "
    "(a<sub>0</sub><sup>2</sup>/sr), and their relative difference, (this software − NIST)/NIST, in percent. 255 angles.</p>",
    "<div class='cols'>" + table("nist_comparison_by_angle.csv", ["Target", "Energy", "θ (°)", "DCS, this software", "DCS, NIST", "Diff. (%)"]) + "</div>",
    f"<h2>S4. Run times (Table 3)</h2><p class='cap'>Native gfortran ELSEPA and the WebAssembly engine in a browser ({E(browser_name)}, headless) on the same "
    f"GitHub Actions runner ({E(machine.replace('Machine:', '').strip())}), run {run_id}; median of three runs, including start-up and output. "
    "The last two columns give the same WebAssembly engine run under Node.js, for reference.</p>",
    table("table3_benchmark.csv", ["Case", "Native gfortran (ms)", "WebAssembly in browser (ms)", "Ratio (browser / native)", "WebAssembly in Node.js (ms)", "Ratio (Node.js / native)"]),
    f"<h2>S5. Test output of CI run {run_id}</h2><p class='cap'>Output of the parity, features, density, override, output, server and browser tests and the benchmarks for version 2.0.0: "
    f"https://github.com/The-Studio-of-Sadiq/Electron-Scattering/actions/runs/{run_id}</p>",
    f"<pre>{E(open(os.path.join(SUP, log_name), encoding='utf-8').read())}</pre>",
]
css = """@page { size: A4; margin: 16mm 15mm; } body { font-family: Arial, Helvetica, sans-serif; font-size: 9.5pt; color: #111; }
h1 { font-size: 16pt; margin: 0 0 4pt; } h2 { font-size: 11.5pt; margin: 16pt 0 3pt; page-break-after: avoid; }
p { margin: 3pt 0 6pt; line-height: 1.35; } p.sub { font-size: 10pt; } p.cap { font-size: 9pt; color: #333; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.5pt; } th, td { border: 0.6pt solid #888; padding: 2pt 4pt; text-align: left; vertical-align: top; }
th { background: #eee; } thead { display: table-header-group; } tr { page-break-inside: avoid; }
.cols { column-count: 2; column-gap: 10mm; } .cols table { font-size: 7.5pt; } .cols th, .cols td { padding: 1pt 3pt; }
pre { font-family: Consolas, 'Courier New', monospace; font-size: 7pt; white-space: pre-wrap; word-break: break-all; line-height: 1.3; }"""
out_html = os.path.abspath("supplementary_data.html")
open(out_html, "w", encoding="utf-8").write(f"<!doctype html><html><head><meta charset='utf-8'><title>Supplementary data</title><style>{css}</style></head><body>{''.join(parts)}</body></html>")
pdf = os.path.abspath(os.path.join("..", "supplementary_data.pdf"))
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
subprocess.run([edge, "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.abspath('edge_profile')}", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", "file:///" + out_html.replace(os.sep, "/")], capture_output=True)
print("wrote", pdf, "and", log_name, f"({len(keep)} lines)")
