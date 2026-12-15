"""Fill the CI-dependent numbers of the manuscript and response letter from a GitHub Actions run.

Usage: python fill_ci.py <run id> [zenodo record id]
Reads the run log with `gh`, then rewrites the CI constants at the top of build_manuscript.py
and response_letter.js. Run from this folder; the repository is ../../Electron-Scattering.
"""
import re, statistics, subprocess, sys

run_id = sys.argv[1]
zenodo = sys.argv[2] if len(sys.argv) > 2 else None
repo = r"..\..\Electron-Scattering"
log = subprocess.run(["gh", "run", "view", run_id, "--log"], cwd=repo, capture_output=True, text=True, encoding="utf-8").stdout
lines = [re.sub(r"^\S+\t[^\t]*\t\S+ ", "", l) for l in log.splitlines()]
if not lines:
    sys.exit("empty log: is the run finished?")

# Parity totals
ref = native = differ = case21 = 0
for l in lines:
    m = re.match(r"PASS\s+(.*)\[wasm vs (.+?)\] (\d+) values, max rel diff \S+, (\d+) not identical", l)
    if not m:
        continue
    name, target, n, d = m.group(1), m.group(2), int(m.group(3)), int(m.group(4))
    if target.startswith("gfortran"):
        native += n
        differ += d
        if "user-supplied density" in name:
            case21 = n
    else:
        ref += n
if any(l.startswith("FAIL") for l in lines):
    sys.exit("the run has FAIL lines")

# Native timings from wasm/benchmark.ts: | Case | WebAssembly | Native gfortran | Ratio |
def ms(text):
    v, unit = text.strip().split()
    return float(v) * (1000 if unit == "s" else 1)

def fmt(x):
    return f"{x / 1000:.2f} s" if x >= 1000 else f"{x:.0f} ms"

native_ms, browser_ms = {}, {}
for l in lines:
    cells = [c.strip() for c in l.strip().strip("|").split("|")]
    if len(cells) == 4 and re.search(r"\d+(\.\d+)? m?s$", cells[2]) and cells[0] != "Case":
        native_ms[cells[0]] = ms(cells[2])
    elif len(cells) == 2 and re.search(r"\d+(\.\d+)? m?s$", cells[1]) and cells[0] != "Case":
        browser_ms[cells[0]] = ms(cells[1])
browser = next((re.sub(r"\s*\(.*", "", l.split("Browser:")[1]).strip() for l in lines if l.startswith("Browser:")), "?")
cpu = next((l.split("Machine:")[1].split("(")[0].strip() for l in lines if l.startswith("Machine:")), "?")

order = ["H, e-, 1 keV", "Au, e-, 1 keV", "Au, e-, 100 keV", "Au, e-, 1 keV, Buckingham polarization",
         "Au, e-, 1 keV, LDA absorption", "Hg, e-, 100 eV + 1 keV (official example)", "H2O, e-, 100 + 200 eV (official example)"]
ratios = []
subs = {}
for i, case in enumerate(order, 1):
    n, w = native_ms[case], browser_ms[case]
    r = w / n
    ratios.append(r)
    subs[f"B{i}N"], subs[f"B{i}W"], subs[f"B{i}R"] = fmt(n), fmt(w), f"{r:.2f}"
rng = f"{min(ratios):.1f}–{max(ratios):.1f}"
version = re.search(r"(\d+)\.", browser.split("/")[-1]).group(1) if "/" in browser else "?"
chrome = f"Google Chrome {version} (headless)" if "Chrome" in browser or "Headless" in browser else browser

subs.update({"CI_RUN_ID": run_id, "REF_VALUES": f"{ref:,}", "NATIVE_VALUES": f"{native:,}", "NOT_IDENTICAL": f"{differ:,}",
             "CASE21_VALUES": f"{case21:,}", "RATIO_RANGE": rng, "Google Chrome VERSION (headless)": chrome, "CPU_MODEL": cpu})
if zenodo:
    subs["ZENODO_ID"] = zenodo

def fill(path, keys):
    s = open(path, encoding="utf-8").read()
    for k in keys:
        if k in subs:
            s = s.replace(f'"{k}"', f'"{subs[k]}"').replace(f"'{k}'", f"'{subs[k]}'").replace(f"zenodo.{k}", f"zenodo.{subs[k]}") if k == "ZENODO_ID" else s.replace(f'"{k}"', f'"{subs[k]}"')
    open(path, "w", encoding="utf-8", newline="").write(s)

fill("build_manuscript.py", list(subs))
s = open("response_letter.js", encoding="utf-8").read()
s = s.replace("ratioRange: 'RATIO_RANGE'", f"ratioRange: '{rng}'").replace("browser: 'BROWSER'", f"browser: '{chrome}'")
if zenodo:
    s = s.replace("zenodo.ZENODO_ID", f"zenodo.{zenodo}")
open("response_letter.js", "w", encoding="utf-8", newline="").write(s)

print(f"reference values {ref:,}; native values {native:,}; not identical {differ:,}; case 21 {case21:,}")
print(f"browser {chrome}; CPU {cpu}; ratio range {rng}")
for i, case in enumerate(order, 1):
    print(f"  {case}: native {subs[f'B{i}N']}, browser {subs[f'B{i}W']}, ratio {subs[f'B{i}R']}")
