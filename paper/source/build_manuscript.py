"""Fill the SoftwareX OSP Word template (v6, March 2026) with the manuscript.

Usage: python build_manuscript.py <unpacked template dir> <figures dir> <out.docx>
Inline markup in the text: **bold**, *italic*, ^{superscript}, _{subscript}.
Revision 1 (November 2026): answers Reviewers 1 and 3; numbers marked CI come from
the GitHub Actions run of the version 1.3.0 code (reference [18]).
"""
import os, re, shutil, struct, sys, zipfile
from xml.sax.saxutils import escape

tpl, figdir, out = sys.argv[1:4]

# ---------------------------------------------------------------- numbers from CI (version 1.3.0)
CI_RUN = "CI_RUN_ID"                 # GitHub Actions run id of the v1.3.0 code
CI_DATE = "18 November 2026"
VERSION = "1.3.0"
ZENODO_DOI = "10.5281/zenodo.ZENODO_ID"
N_REF_VALUES = "REF_VALUES"          # values compared with the stored reference tables
N_NATIVE_VALUES = "NATIVE_VALUES"    # values compared with native gfortran ELSEPA
N_NOT_IDENTICAL = "NOT_IDENTICAL"    # of those, not bit-identical (near-zero Sherman values, error estimates)
CASE21_VALUES = "CASE21_VALUES"      # values compared for case 21
BENCH = [  # case, native gfortran, WebAssembly in Chrome, ratio (same CI runner)
    ("H, e^{−}, 1 keV", "B1N", "B1W", "B1R"),
    ("Au, e^{−}, 1 keV", "B2N", "B2W", "B2R"),
    ("Au, e^{−}, 100 keV", "B3N", "B3W", "B3R"),
    ("Au, e^{−}, 1 keV, Buckingham polarization", "B4N", "B4W", "B4R"),
    ("Au, e^{−}, 1 keV, LDA absorption", "B5N", "B5W", "B5R"),
    ("Hg, e^{−}, 100 eV + 1 keV (official example)", "B6N", "B6W", "B6R"),
    ("H_{2}O, e^{−}, 100 + 200 eV (official example)", "B7N", "B7W", "B7R"),
]
BENCH_RANGE = "RATIO_RANGE"          # e.g. "1.3–1.6"
BROWSER = "Google Chrome VERSION (headless)"
CPU = "CPU_MODEL"

work = out + ".build"
shutil.rmtree(work, ignore_errors=True)
shutil.copytree(tpl, work)

FONT = '<w:rFonts w:ascii="Arial" w:eastAsia="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
TOKEN = re.compile(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*|\^\{[^}]*\}|_\{[^}]*\})")


def runs(text, size=22, bold=False, italic=False):
    xml = []
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i, va, t = bold, italic, None, part
        if part.startswith("**"):
            b, t = True, part[2:-2]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            i, t = True, part[1:-1]
        elif part.startswith("^{"):
            va, t = "superscript", part[2:-1]
        elif part.startswith("_{"):
            va, t = "subscript", part[2:-1]
        rpr = FONT + ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + \
            (f'<w:vertAlign w:val="{va}"/>' if va else "") + f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
        xml.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(t)}</w:t></w:r>')
    return "".join(xml)


def para(text, size=22, bold=False, italic=False, style=None, after=120, before=0, jc=None, keep=False, ind=None):
    ppr = (f'<w:pStyle w:val="{style}"/>' if style else "") + ("<w:keepNext/>" if keep else "") + \
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="276" w:lineRule="auto"/>' + \
        (f'<w:ind w:left="{ind[0]}" w:hanging="{ind[1]}"/>' if ind else "") + (f'<w:jc w:val="{jc}"/>' if jc else "")
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs(text, size, bold, italic)}</w:p>"


H1 = lambda t: para(t, 24, True, style="Heading1", before=360, after=120, keep=True)
H2 = lambda t: para(t, 22, True, style="Heading2", before=240, after=120, keep=True)
H3 = lambda t: para(t, 22, True, True, style="Heading3", before=200, after=80, keep=True)
P = lambda t: para(t)
CAP = lambda t: para(t, 20, after=240)

# ---------------------------------------------------------------- figures
rels, imgs = [], [0]


def figure(fname, caption, width_in=6.3):
    src = os.path.join(figdir, fname)
    w, h = struct.unpack(">II", open(src, "rb").read()[16:24])
    cx = int(width_in * 914400)
    cy = int(cx * h / w)
    imgs[0] += 1
    n = imgs[0]
    rid = f"rIdFig{n}"
    os.makedirs(os.path.join(work, "word", "media"), exist_ok=True)
    shutil.copy(src, os.path.join(work, "word", "media", f"figure{n}.png"))
    rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/figure{n}.png"/>')
    drawing = (
        f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{100 + n}" name="Figure {n}" descr="{escape(caption.split(":")[0])}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{n}" name="figure{n}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        "</a:graphicData></a:graphic></wp:inline></w:drawing>")
    return (f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="60"/><w:jc w:val="center"/></w:pPr><w:r>{drawing}</w:r></w:p>'
            + CAP(caption))


# ---------------------------------------------------------------- tables
BORDERS = ('<w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
           '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
           '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tblBorders>')


def table(header, rows, widths, size=18):
    total = sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def cell(text, w, bold):
        paras = "".join(
            f'<w:p><w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/></w:pPr>{runs(line, size, bold)}</w:p>'
            for line in str(text).split("\n"))
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{paras}</w:tc>'

    def row(cells, bold, head=False):
        trpr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if head else "") + "</w:trPr>"
        return "<w:tr>" + trpr + "".join(cell(c, w, bold) for c, w in zip(cells, widths)) + "</w:tr>"

    body = (row(header, True, True) if header else "") + "".join(row(r, False) for r in rows)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/>{BORDERS}<w:tblLayout w:type="fixed"/>'
            '<w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
            f'<w:tblLook w:val="0400" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{body}</w:tbl>")


def table_caption(t):  # caption above the table
    return para(t, 20, before=200, after=80, keep=True)


# ---------------------------------------------------------------- content
B = []
B.append(para("Electron Scattering Simulator: ELSEPA elastic-scattering calculations in the web browser", 32, True, style="Title", after=240))
B.append(para("Golam Kuadir Khan Prince^{a,*}, Md. Mahabub Hossain^{b}, Pankaj Bhowmik^{c}", 22, after=120))
for t in ["^{a} Department of Electrical and Electronic Engineering, Faculty of Computer Science and Engineering, Hajee Mohammad Danesh Science and Technology University, Dinajpur 5200, Bangladesh",
          "^{b} Department of Electronics and Communication Engineering, Faculty of Computer Science and Engineering, Hajee Mohammad Danesh Science and Technology University, Dinajpur 5200, Bangladesh",
          "^{c} Department of Computer Science and Engineering, Faculty of Computer Science and Engineering, Hajee Mohammad Danesh Science and Technology University, Dinajpur 5200, Bangladesh"]:
    B.append(para(t, 20, after=40))
B.append(para("^{*} Corresponding author. E-mail: golamkuadirkhanprince@gmail.com", 20, before=80, after=40))
B.append(para("E-mail addresses: golamkuadirkhanprince@gmail.com (G.K.K. Prince), mahabub@hstu.ac.bd (M.M. Hossain), pankaj.cshstu@gmail.com (P. Bhowmik)", 20, after=40))
B.append(para("ORCID: G.K.K. Prince 0009-0009-6843-1775; M.M. Hossain 0000-0003-2840-5352; P. Bhowmik 0000-0003-2296-5308", 20, after=120))

B.append(H1("Abstract"))
B.append(P("ELSEPA is the reference Fortran code for Dirac partial-wave calculations of elastic electron and positron scattering by atoms, ions, and molecules, but it must be compiled and driven through hand-written input files. The Electron Scattering Simulator runs the unmodified ELSEPA programs, compiled to WebAssembly, in the web browser, with no installation or server. A graphical workbench adds user-defined energy grids and electron densities, run comparison, and overlay of experimental data. In 21 automated test cases, all printed cross sections and differential cross sections equal those of native ELSEPA, and in five cases they agree with the NIST SRD 64 database to within 0.04%."))
B.append(H1("Keywords"))
B.append(P("Elastic electron/positron scattering; Dirac partial-wave analysis; ELSEPA; WebAssembly"))

B.append(H1("Metadata"))
B.append(table_caption("Code metadata"))
B.append(table(["Nr", "Code metadata description", "Metadata"], [
    ["C1", "Current code version", f"v{VERSION}"],
    ["C2", "Permanent link to code/repository used for this code version", f"https://github.com/The-Studio-of-Sadiq/Electron-Scattering (release: https://github.com/The-Studio-of-Sadiq/Electron-Scattering/releases/tag/{VERSION}; archive: https://doi.org/{ZENODO_DOI})"],
    ["C3", "Legal code license", "MIT License (application code). The bundled ELSEPA source and data (Salvat, Jablonski and Powell [1]) remain under their authors' CPC Program Library licence; see Licence.txt."],
    ["C4", "Code versioning system used", "git"],
    ["C5", "Software code languages, tools and services used", "TypeScript, React 19, Vite 6, Tailwind CSS 4, Recharts, KaTeX; ELSEPA Fortran 77 source compiled to WebAssembly with netlib f2c and Emscripten; optional server: Node.js/Express.js with GNU Fortran (gfortran)"],
    ["C6", "Compilation requirements, operating environments and dependencies", "Use: Chrome 87+, Edge 88+, Firefox 114+ or Safari 15+ (WebAssembly, ES-module Web Workers; service workers for offline use); no installation, and works offline once installed as a PWA. Building or self-hosting: Node.js ^20.19.0 or ≥ 22.12.0 and npm (dependencies in package.json); optional native server: GNU Fortran (gfortran); Docker optional. Rebuilding the WebAssembly engine: Emscripten and netlib f2c (wasm/build.sh)."],
    ["C7", "If available, link to developer documentation/manual", "https://github.com/The-Studio-of-Sadiq/Electron-Scattering/blob/main/Documentation.md"],
    ["C8", "Support email for questions", "golamkuadirkhanprince@gmail.com"],
], [567, 3554, 5239], size=20))

# 1
B.append(H1("1. Motivation and significance"))
B.append(P("Elastic scattering of electrons and positrons by atoms, ions, and molecules underlies Auger-electron and X-ray photoelectron spectroscopy, electron-probe microanalysis, electron microscopy, and Monte Carlo simulation of electron transport and dosimetry, all of which need accurate differential and integrated cross sections and spin-polarization functions from relativistic quantum mechanics."))
B.append(P("ELSEPA, by Salvat, Jablonski, and Powell [1,2], is the de facto reference code for these calculations. It solves the radial Dirac equation by partial-wave analysis for a local central potential, with a choice of nuclear charge distributions, atomic electron densities, and exchange, correlation–polarization, and absorption models, a muffin-tin model for atoms in solids, and an independent-atom model for molecules (ELSCATM)."))
B.append(P("Natively, ELSEPA is used by compiling the Fortran source once, writing fixed-format input files, and parsing and plotting plain-text output tables. This is a barrier for students, for researchers outside computational atomic physics, and for anyone exploring parameter space interactively. The Electron Scattering Simulator removes it: the original ELSEPA code, compiled to WebAssembly, runs inside a graphical workbench in the browser, with no installation, compiler, or server, and the workbench adds energy sweeps, run comparison, and overlay of experimental data. Its objectives are to (i) run the original ELSEPA code in the browser, without installation, compilation, or hand-written input files; (ii) visualize cross sections, spin observables, potentials, phase shifts, and amplitudes interactively; (iii) support parameter studies through energy sweeps, run comparison, and selectable physical models; (iv) overlay uploaded experimental data on calculated results; and (v) verify the browser engine automatically against native ELSEPA on every code change."))
B.append(P("A graphical front end should not take control away from researchers. Version 1.3 therefore exposes two capabilities of ELSEPA that go beyond its built-in models: users can supply their own electron density, which ELSEPA reads instead of its tabulated Dirac–Fock densities (its authors recommend a user-supplied density for accurate results for ions [2]), and they can define the energy grid of a sweep as a logarithmic range or as an explicit list of up to 100 energies. Both run the same ELSEPA code and are covered by the automated tests (Section 2.3)."))
B.append(P("The software is new, and it has not yet been adopted outside the development team, so its impact on the community is so far potential rather than demonstrated. Its intended users are the existing ELSEPA community, which is large: ScienceDirect lists 43 articles citing the 2021 version of ELSEPA alone (October 2026), and the applications in Section 1.1 show its use in electron spectroscopy, microscopy, and Monte Carlo transport. They also include students and non-specialists for whom compiling Fortran is a barrier. To make adoption possible and traceable, the source code, tests, and documentation are public, every release is archived with a DOI [4], and a hosted instance needs no installation."))
B.append(P("In a typical session the user chooses a target, projectile, energy, and models, runs ELSEPA, and plots, saves, or exports the results."))
B.append(H2("1.1. Related work"))
B.append(P("ELSEPA [1] and its 2021 update [2] build on the relativistic partial-wave method of Fernández-Varea, Mayol, and Salvat [5], the RADIAL package for Dirac phase shifts [6], and the muffin-tin optical-model potential of Bote et al. [7]."))
B.append(P("The Python wrapper pyelsepa [3] runs the native ELSEPA binaries through Docker from scripts and has been used in published work, for example to obtain elastic cross sections for ultrafast electron diffraction [8]. More generally, ELSEPA is used as a batch cross-section generator inside script-driven or Monte Carlo pipelines rather than interactively."))
B.append(P("ELSEPA-derived cross sections are used in the CASINO SEM simulation package [9] and serve as a benchmark for the Goudsmit–Saunderson multiple-scattering model in Geant4 [10], and applied Monte Carlo studies use ELSEPA as a cross-section source, for example in sensitivity analyses of SEM simulations [11] and secondary-electron-yield studies of Al_{2}O_{3} [12], germanium [13], and SiO_{2} [14]. None of this work provides a graphical interface; to the authors’ knowledge, no graphical or web-based front end for ELSEPA has been reported before."))

# 2
B.append(H1("2. Software description"))
B.append(P("The Electron Scattering Simulator is a web application around ELSEPA’s ELSCATA (atoms) and ELSCATM (molecules) programs, compiled to WebAssembly so that they run in the browser. A hosted instance is available at https://electron-scattering.onrender.com, and details are in the repository’s Documentation.md."))
B.append(H2("2.1. Software architecture"))
B.append(P("Four figures describe the architecture: the system context (Fig. 1), the physics engine (Fig. 2), the data flow of a simulation request (Fig. 3), and the technology stack and deployment (Fig. 4). Vector (SVG) versions of the figures, and the script that draws them, are in the docs/figures folder of the repository."))
B.append(figure("Figure_1.png", "Fig. 1. System context: the browser application runs ELSEPA locally and can optionally use a server with native ELSEPA; runs are stored in the browser, and experimental data are imported by the user."))
B.append(P("Fig. 2 shows how the interface settings become an ELSEPA input deck, how ELSEPA computes the potential, phase shifts, amplitudes, and observables, and how its output files are parsed for display. Fig. 3 traces a simulation request through the router, which uses the native server when available and the browser engine otherwise, to the parsed, displayed, and stored results."))
B.append(figure("Figure_2.png", "Fig. 2. Physics engine: from interface settings to the ELSEPA input deck, the ELSEPA calculation, and the parsed results."))
B.append(figure("Figure_3.png", "Fig. 3. Data flow of a simulation request."))
B.append(P("The client is a React 19 and TypeScript single-page application (Vite, Tailwind CSS, Recharts, KaTeX), packaged as an installable Progressive Web App that works offline (Fig. 4). The engine is the original Fortran 77 source of the 2005 version of ELSEPA [1] with its 206 atomic data tables (Z = 1–103); only file handling was changed. The build translates the Fortran to C with netlib f2c [15] and compiles it with Emscripten [16] into a 0.24 MB WebAssembly module with 4 MB of preloaded data, avoiding the COMMON-block problems of direct Fortran-to-WebAssembly compilation. Each calculation runs in a Web Worker on a fresh module instance, so no state carries over between runs; the client writes the input deck, and a user-supplied density file if any, and reads ELSEPA’s output files from an in-memory file system. An optional Express.js server (Docker) runs the same Fortran compiled with gfortran; when it is absent or fails, the browser engine is used. The server’s source viewer is read-only, and the interface disables editing, unless editing is explicitly enabled for local development, so a public deployment cannot be used to change or recompile the code. A simplified TypeScript model with approximate phase shifts is included for qualitative demonstrations only; it must be selected explicitly, and its results are marked as approximate."))
B.append(figure("Figure_4.png", "Fig. 4. Technology stack and deployment."))
B.append(H2("2.2. Software functionalities"))
B.append(P("The main features of the software are:"))
for t in [
    "**Atomic workbench** – ELSCATA calculations for electrons and positrons on neutral atoms and positive ions (Z = 1–103, E ≥ 10 eV), free or in a solid (muffin-tin model), with a choice of nuclear charge distribution (point, uniform, Fermi, Helm), electron density (Dirac–Fock, DHFS, TFD, TFM, or a user-supplied density file), exchange (Furness–McCarthy, Riley–Truhlar, Thomas–Fermi), correlation–polarization (Buckingham, LDA), and LDA absorption (Fig. 5). Every input that ELSCATA accepts can be set; quantities that ELSEPA determines itself, such as the nuclear-model parameters and the angular grid of its output, are shown read-only when the ELSEPA engine is selected. Outputs are the DCS (linear, logarithmic, or polar plots), the Sherman function and spin-rotation functions *T* and *U*, potentials, phase shifts, the input deck, the elastic, transport, and absorption cross sections, and ELSEPA’s warnings, all exportable as CSV or JSON; six presets load benchmark cases.",
    "**User-supplied electron densities** – a table of the radial density (r in bohr, ρ in electrons per bohr^{3}, in the format of ELSEPA’s own density files) is checked on upload, its integrated electron number is compared with Z − q (a check of normalization, not of physical accuracy), and ELSEPA reads it through its file-density option (MELEC 5).",
    "**Molecular mode (ELSCATM)** – independent-atom calculations with orientational averaging, giving coherent and incoherent DCSs, for preset (H_{2}O, CO_{2}, CH_{4}, N_{2}, C_{6}H_{6}, UF_{6}) or user-defined geometries.",
    "**Energy sweeps** – ELSEPA runs over a default grid of 16 energies from 10 eV to 1 MeV, a logarithmic range, or a user-defined list of up to 100 energies (10 eV to 1 GeV), with log–log plots of the elastic and transport cross sections; batch runs cover lists of elements.",
    "**Saved runs and comparison** – runs are stored locally with their parameters and can be imported and exported as JSON, overlaid (up to six), or compared as percentage differences.",
    "**Experimental datasets** – upload of experimental differential cross sections as .dat, .csv, or .txt files (angle and cross-section columns), which are plotted directly against the computed curves.",
    "**In-browser ELSEPA engine** – calculations run locally in WebAssembly, also offline, or natively on a self-hosted server with gfortran.",
]:
    B.append(para(t, ind=(360, 0)))
B.append(P("A successful run is not by itself evidence of physical accuracy. ELSEPA accepts energies down to a few eV, but at low energies its results can be sensitive to the selected semi-empirical correlation–polarization and absorption models, and for molecules the independent-atom approximation neglects chemical bonding and multiple scattering within the molecule, which limits its accuracy, particularly at low energies. The application passes ELSEPA’s own warnings on to the user."))
B.append(figure("Figure_5.png", "Fig. 5. Input panel of the atomic workbench, set up for 100 keV electrons on gold (the preset used in Section 3).", 6.0))

B.append(H2("2.3. Testing and validation"))
B.append(P("We validated the software at three levels: equivalence with native ELSEPA, agreement with an established reference database, and tests of the surrounding application code. All inputs, reference outputs, and scripts are in the repository, and the tests (a parity test, a features test, an output test, a server test, a browser test, and benchmarks) run in GitHub Actions on every change. The data of the tables in this section are also provided as supplementary data."))
B.append(H3("2.3.1. Equivalence with native ELSEPA"))
B.append(P(f"The parity test (Table 1) covers H, Cu, Au, and Hg atoms, a gold ion, and H_{{2}}O; electrons and positrons from 100 eV to 100 keV; the exchange, polarization, absorption, nuclear, density, and muffin-tin options, including a user-supplied density; decks written by the application; and the two example inputs of the official ELSEPA distribution. It compares every number in every DCS output file, including the integrated cross sections, between the WebAssembly engine, gfortran-compiled ELSEPA, and, for cases 1–13, stored reference tables, with a relative tolerance of 10^{{−5}} (10^{{−9}} absolute for the Sherman function, and one unit in the last digit for ELSEPA’s two-digit error estimate). The comparison is of the numbers as ELSEPA prints them (six significant digits for cross sections and DCS values), not of the floating-point values inside the two programs, and it applies to the tested cases. In the CI run for version {VERSION} [18], all {N_REF_VALUES} values compared with the reference tables were identical. Of {N_NATIVE_VALUES} values compared with native ELSEPA, every printed cross section and DCS value was identical; the {N_NOT_IDENTICAL} values that differed were near-zero Sherman values or error estimates, reflecting differences between the f2c and gfortran math libraries. In case 21, gold’s own Dirac–Fock density table supplied as a user file reproduces the built-in calculation (case 4) exactly, which checks the user-density path end to end."))
parity = [
    ("1", "H, e^{−}, 1 keV", "FM exchange", "0.102034", "3,648"),
    ("2", "Cu, e^{−}, 1 keV", "FM exchange", "4.87794", "3,648"),
    ("3", "Cu, e^{−}, 100 keV", "FM exchange", "0.210750", "3,648"),
    ("4", "Au, e^{−}, 1 keV", "FM exchange", "8.94335", "3,648"),
    ("5", "Au, e^{−}, 100 keV", "FM exchange", "0.747618", "3,648"),
    ("6", "Cu, e^{+}, 1 keV", "No exchange", "4.12546", "3,648"),
    ("7", "Cu, e^{+}, 100 keV", "No exchange", "0.205941", "3,648"),
    ("8", "Au, e^{−}, 1 keV", "FM; Buckingham, α = 36 a_{0}^{3} (app-built deck)", "9.50602", "3,650"),
    ("9", "Hg, e^{−}, 1 keV", "FM; Buckingham, α = 33.9 a_{0}^{3} (app-built deck)", "9.82434", "3,650"),
    ("10", "Cu, e^{+}, 500 eV", "Buckingham, α = 42.5 a_{0}^{3} (app-built deck)", "4.88816", "3,650"),
    ("11", "Au, e^{−}, 1 keV", "FM; LDA absorption (app-built deck)", "8.02278", "3,654"),
    ("12", "Hg, e^{−}, 100 eV and 1 keV", "Official ELSEPA example: LDA polarization and absorption", "31.7987; 8.83717", "7,312"),
    ("13", "H_{2}O, e^{−}, 100 and 200 eV", "Official ELSCATM example (molecule)", "n/a", "13,410"),
    ("14", "Au^{+} (q = 1), e^{−}, 1 keV", "FM; positive ion", "19.6338^{a}", "3,650"),
    ("15", "Cu, e^{−}, 1 keV", "FM; muffin-tin (solid)", "4.12421", "3,649"),
    ("16", "Hg, e^{−}, 100 eV", "FM; LDA polarization", "37.1256", "3,650"),
    ("17", "Au, e^{−}, 100 keV", "FM; Helm nucleus", "0.747618", "3,648"),
    ("18", "Au, e^{−}, 1 keV", "FM; TFD density", "11.2108", "3,654"),
    ("19", "Au, e^{−}, 1 keV", "FM; DHFS density", "8.00172", "3,654"),
    ("20", "Au, e^{−}, 1 keV", "FM; TFM density", "13.5487", "3,654"),
    ("21", "Au, e^{−}, 1 keV", "FM; user-supplied density (gold’s Dirac–Fock table as a user file)", "8.94335", CASE21_VALUES),
]
B.append(table_caption(f"Table 1. Parity test cases (CI run [18]). Unless stated otherwise, atomic cases use a Fermi nucleus and the Dirac–Fock density; FM, Furness–McCarthy exchange; σ_{{el}}, total elastic cross section printed by ELSEPA. Cases 1–13 are also compared with reference tables (validations folder of the repository); cases 14–21 test the options added in versions 1.2 and 1.3. In every tested case, all printed cross sections and DCS values agreed exactly at ELSEPA’s output precision. ^{{a}} For an ion, the long-range Coulomb field makes the DCS diverge at small angles and the total elastic cross section infinite; ELSEPA therefore computes the DCS only for θ > 1° and integrates it only over θ > 1°, and says so in its output. This restricted value is what is listed."))
B.append(table(["Case", "Target, projectile, energy", "Model options", "σ_{el} (a_{0}^{2})", "Values compared", "Result"],
               [list(r) + ["Pass"] for r in parity], [620, 2200, 3300, 1340, 1100, 800]))

B.append(H3("2.3.2. Comparison with the NIST reference database"))
B.append(P("We also compared the results with the NIST Electron Elastic-Scattering Cross-Section Database (SRD 64) [17] for the five electron cases of Table 1 without polarization or absorption (retrieved 29 October 2026). The NIST values were computed by Salvat and co-workers with the same theory that underlies ELSEPA, so this comparison checks the implementation and its output processing against established reference values; it is not a validation of the physics against experiment. Over 255 angles (every 10°; every 1° for gold at 1 keV), the application agrees with NIST to within 0.04% in all total cross sections and DCS values (Table 2), including the deep DCS minima of gold, three to four orders of magnitude below the forward value."))
B.append(table_caption("Table 2. Comparison with NIST SRD 64 [17] (electrons, Furness–McCarthy exchange). DCS differences are relative, over every 10° (every 1° for Au at 1 keV; NIST gives no 0° value at 100 keV)."))
B.append(table(["Target, energy", "σ_{el}, this software (a_{0}^{2})", "σ_{el}, NIST (a_{0}^{2})", "Difference in σ_{el} (%)", "Angles compared", "Max. DCS difference (%)", "Mean DCS difference (%)"], [
    ["H, 1 keV", "0.102034", "0.1020399", "−0.006", "19", "0.003", "0.0005"],
    ["Cu, 1 keV", "4.87794", "4.878", "−0.001", "19", "0.004", "0.002"],
    ["Cu, 100 keV", "0.210750", "0.2108250", "−0.036", "18", "0.039", "0.018"],
    ["Au, 1 keV", "8.94335", "8.944", "−0.007", "181", "0.021", "0.003"],
    ["Au, 100 keV", "0.747618", "0.7478807", "−0.035", "18", "0.035", "0.015"],
], [1300, 1400, 1300, 1340, 1100, 1460, 1460]))

B.append(H3("2.3.3. Tests of the application code"))
B.append(P("Further tests cover the surrounding code. Cases 8–11 and 14–21 of the parity test use decks written by the application’s input generator, guarding against input-formatting errors such as one, found during development, that misread the polarizability by a factor of 10^{22}. An output test checks that the application reads every quantity ELSEPA computes, that the spin-rotation functions computed from the amplitudes satisfy *S*^{2} + *T*^{2} + *U*^{2} = 1 to within 10^{−4} together with ELSEPA’s Sherman function, that each model option the interface offers reaches ELSEPA, as confirmed by ELSEPA’s output header, and that every field the interface lets the user edit with the ELSEPA engine changes the input deck while the read-only ones do not. A features test checks the parsing and validation of energy lists and density files. A server test checks that the optional native server answers single runs, sweeps, and molecular runs with ELSEPA, rejects invalid input instead of returning approximate results, uses the TypeScript model only on request, and refuses source edits unless they are enabled. A browser test builds the application, serves it without any server-side code, runs a calculation in headless Chrome (σ_{el} = 8.94335 a_{0}^{2} for gold at 1 keV), and repeats it offline from the service-worker cache with the same result."))
B.append(H3("2.3.4. Manual checks and run time"))
B.append(P(f"Earlier hand checks against a locally compiled ELSEPA (17 DCS values for H, Cu, and Au) were also identical. Table 3 compares run times in a real browser with native ELSEPA on the same machine in the CI run [18]: the WebAssembly engine in {BROWSER} takes {BENCH_RANGE} times as long as native gfortran ELSEPA, including the browser’s worker start-up and the transfer of the results to the page. Single-energy calculations take from well under a second to a few seconds, which is adequate for interactive use; the advantage of the software is accessibility, not speed."))
B.append(table_caption(f"Table 3. Run times of native gfortran ELSEPA and of the WebAssembly engine in a browser ({BROWSER}) for the same inputs, on the same GitHub Actions runner ({CPU}); median of three runs, including start-up and output [18]."))
B.append(table(["Case", "Native gfortran", "WebAssembly in browser", "Ratio (browser / native)"],
               [list(r) for r in BENCH], [4160, 1700, 1800, 1700]))

# 3
B.append(H1("3. Illustrative examples"))
B.append(P("Consider 100 keV electrons on gold (Z = 79), available as a preset (Fig. 5). With a Fermi nucleus, the Dirac–Fock density, Furness–McCarthy exchange, and Buckingham polarization (which ELSEPA switches off above 10 keV), the application writes an ELSCATA input deck whose main keywords are:"))
B.append(para("IZ 79, MNUCL 3, NELEC 79, MELEC 4, MUFFIN 0, IELEC -1, MEXCH 1, MCPOL 1, MABS 0, IHEF 2, EV 1.00000e+5", 20, ind=(360, 0)))
B.append(P("The deck runs in the browser’s WebAssembly worker in about a second. The dashboard (Fig. 6) shows the integrated cross sections (σ_{el} = 0.748 a_{0}^{2}, σ_{1} = 0.005 a_{0}^{2}, σ_{2} = 0.011 a_{0}^{2}, from 1,140 partial waves) and the DCS from 0° to 180°; further tabs show the Sherman and spin-rotation functions, a polar plot, the potentials, the phase shifts, and the input deck, and every result can be saved, compared, or exported. Replacing the electron density by a user file, or the single energy by a list of energies, takes one further step in the same form."))
B.append(figure("Figure_6.png", "Fig. 6. Results dashboard for 100 keV electrons on gold: integrated cross sections, kinematics, and the DCS on a logarithmic scale."))
B.append(H2("3.1. Comparison of workflows"))
B.append(P("Table 4 compares common tasks with native ELSEPA and with this software. Native ELSEPA is compiled once and accepts several energies in one input file, so its main costs are writing input files and processing the output; for large scripted batches, native ELSEPA or pyelsepa [3] remains the better tool."))
B.append(table_caption("Table 4. Qualitative comparison of workflows."))
B.append(table(["Task", "Native ELSEPA", "Electron Scattering Simulator"], [
    ["Setting up", "Compile the Fortran source once with a Fortran compiler", "Open a web page, or install it as an app; no compiler"],
    ["One calculation", "Write a fixed-format keyword file, run the program, read and plot the output tables with other tools", "Fill in a form and run; the results are parsed and plotted"],
    ["Several energies", "List several EV lines in one input file; one output file per energy, to be collected for plotting", "Choose a grid or type a list; cross sections are plotted against energy"],
    ["Comparing models", "Run each model and compare the output files with one's own scripts", "Save each run and overlay them or show percentage differences"],
    ["Comparison with measured or NIST data", "Convert units and formats and plot with other tools", "Upload a two-column file; it is overlaid on the calculated DCS"],
    ["Large scripted batches, HPC use", "Well suited (directly or through pyelsepa [3])", "Not the intended use"],
], [2100, 3630, 3630]))

# 4
B.append(H1("4. Impact"))
B.append(P("**New research questions.** Because a full ELSEPA calculation takes from well under a second to a few seconds in the browser, model dependence can be explored interactively rather than in batch: how the choice of exchange, correlation–polarization, absorption, nuclear, and density models, including user-supplied densities, moves the positions and depths of DCS minima and the Sherman function, across many targets and energies, or how muffin-tin and free-atom cross sections differ for a given solid. The WebAssembly module, which is tested against native ELSEPA in CI on every code change, can also be reused by other web-based tools, for example Monte Carlo transport demonstrations that need elastic cross sections on demand."))
B.append(P("**Improvement of existing research.** ELSEPA cross sections feed Monte Carlo simulations of electron transport, SEM imaging, and secondary-electron emission [9–14]. The software shortens the step of producing and checking them: a target, energy grid, and model set are chosen in one form, runs can be compared as percentage differences, and measured or NIST data [17] can be overlaid on the calculated DCS. For the tested cases, the parity tests (Section 2.3) show that the browser engine reproduces native ELSEPA’s printed output, so its numbers can be used in place of native ELSEPA output."))
B.append(P("**Change in daily practice.** Writing input files and processing output tables (Table 4) is replaced by a form and a button, on any computer with a browser, including laboratory or classroom machines where users cannot install compilers. This makes relativistic elastic-scattering calculations usable in teaching: students can see the effect of the projectile’s charge, the target’s atomic number, or the energy on the DCS and spin polarization within a single lecture."))
B.append(P("**Use within and outside the intended user group.** The software was released publicly in 2026; it has not yet been adopted outside the development team, and no publications that use it exist yet (Section 1). To support uptake, the source code, tests, and documentation are public, a hosted instance is available, and each version is archived with a DOI [4] so that its use can be cited. The approach, f2c translation, compilation to WebAssembly, and continuous parity testing against native builds, is a reusable route for bringing other legacy scientific Fortran codes to the web without rewriting their physics."))
B.append(P("**Commercial use.** There is no commercial use. ELSEPA’s licence permits academic and non-profit use only, so the software is intended for research and education."))

# 5
B.append(H1("5. Conclusions"))
B.append(P("The Electron Scattering Simulator runs the original ELSEPA programs, compiled to WebAssembly, in an installable web interface, and adds user-defined energy grids and electron densities, run comparison, and data overlay. Automated tests show that, in the 21 tested cases, it reproduces every printed cross section and differential cross section of native ELSEPA and agrees with the NIST database to within 0.04%. Its application code is released under the MIT license; the bundled ELSEPA code remains under its authors’ licence."))
B.append(P("Limitations remain: the engine is the 2005 version of ELSEPA, and the 2021 version [2], which computes phase shifts with RADIAL and uses the muffin-tin potential of Bote et al. [7], is not yet integrated; molecules are treated in ELSCATM’s independent-atom approximation, which is less accurate at low energies; at low energies the results can be sensitive to ELSEPA’s semi-empirical polarization and absorption models; slowly converging calculations, such as positive ions, take noticeably longer in the browser; and independent adoption has yet to be demonstrated. Planned work includes integrating the 2021 version of ELSEPA, extended molecular calculations, and links to reference databases."))

B.append(H1("Acknowledgements"))
B.append(P("The authors would like to express sincere gratitude to the HSTU Research Society for providing the institutional platform and supportive environment necessary for developing this software."))
B.append(H1("CRediT authorship contribution statement"))
B.append(P("**Golam Kuadir Khan Prince:** Conceptualization, Software, Validation, Visualization, Writing – original draft. **Md. Mahabub Hossain:** Supervision, Methodology, Writing – review & editing. **Pankaj Bhowmik:** Investigation, Writing – review & editing."))
B.append(H1("Declaration of competing interest"))
B.append(P("The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper."))
B.append(H1("Funding"))
B.append(P("This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors."))
B.append(H1("Data availability"))
B.append(P("The software, test inputs, reference outputs, and validation scripts are openly available in the GitHub repository (code metadata C2) and archived on Zenodo [4]. The data of Tables 1–3, the per-angle NIST comparison, and the test output of the CI run [18] are provided as supplementary data (supplementary_data.pdf)."))
B.append(H1("Declaration of generative AI and AI-assisted technologies in the manuscript preparation process"))
B.append(P("During the preparation of this work the authors used Claude (Anthropic) to assist with software development, test and figure scripts, and editing of the manuscript; in revising the software, the authors also used Gemini (Google) and GPT (OpenAI) for code generation and review. After using these tools, the authors reviewed and edited the content as needed and take full responsibility for the content of the published article."))

B.append(H1("References"))
refs = [
    "F. Salvat, A. Jablonski, C.J. Powell, ELSEPA – Dirac partial-wave calculation of elastic scattering of electrons and positrons by atoms, positive ions and molecules, Comput. Phys. Commun. 165 (2005) 157–190. https://doi.org/10.1016/j.cpc.2004.09.006",
    "F. Salvat, A. Jablonski, C.J. Powell, ELSEPA – Dirac partial-wave calculation of elastic scattering of electrons and positrons by atoms, positive ions and molecules (new version announcement), Comput. Phys. Commun. 261 (2021) 107704. https://doi.org/10.1016/j.cpc.2020.107704",
    "J. Hidding, pyelsepa: a Python wrapper for ELSEPA, Netherlands eScience Center / Delft University of Technology, 2017. https://github.com/eScatter/pyelsepa, https://doi.org/10.5281/zenodo.1045193",
    f"G.K.K. Prince, M.M. Hossain, P. Bhowmik, Electron Scattering: a complete PWA of ELSEPA software with GUI (version {VERSION}) [software], Zenodo, 2026. https://doi.org/{ZENODO_DOI}",
    "J.M. Fernández-Varea, R. Mayol, F. Salvat, Cross sections for elastic scattering of fast electrons and positrons by atoms, Nucl. Instrum. Methods Phys. Res. B 82 (1993) 39–45. https://doi.org/10.1016/0168-583X(93)95079-K",
    "F. Salvat, J.M. Fernández-Varea, RADIAL: a Fortran subroutine package for the solution of the radial Schrödinger and Dirac wave equations, Comput. Phys. Commun. 240 (2019) 165–177. https://doi.org/10.1016/j.cpc.2019.02.011",
    "D. Bote, F. Salvat, A. Jablonski, C.J. Powell, The effect of inelastic absorption on the elastic scattering of electrons and positrons in amorphous solids, J. Electron Spectrosc. Relat. Phenom. 175 (2009) 41–54. https://doi.org/10.1016/j.elspec.2009.07.003",
    "G. Brassem, C. Viernes, G. Sciaini, On the overestimation of efficiency in relativistic electron scattering, Ultrafast Sci. 6 (2026) 0129. https://doi.org/10.34133/ultrafastscience.0129",
    "H. Demers, N. Poirier-Demers, A.R. Couture, D. Joly, M. Guilmain, N. de Jonge, D. Drouin, Three-dimensional electron microscopy simulation with the CASINO Monte Carlo software, Scanning 33 (2011) 135–146. https://doi.org/10.1002/sca.20262",
    "M. Novak, On the new and accurate (Goudsmit–Saunderson) model for describing e^{−}/e^{+} multiple Coulomb scattering (Geant4 technical note), arXiv:2410.13361, 2024. https://doi.org/10.48550/arXiv.2410.13361",
    "K.T. Arat, C.W. Hagen, Model sensitivity analysis of Monte-Carlo based SEM simulations, Results Phys. 19 (2020) 103545. https://doi.org/10.1016/j.rinp.2020.103545",
    "J. Zhang, Y. Niu, R. Yan, R. Zhang, M. Cao, Y. Li, C. Liu, J. Zhang, W. Luo, An extension of first principle combined Monte Carlo method to simulate secondary electron yield of anisotropic crystal Al_{2}O_{3}, J. Appl. Phys. 135 (2024) 013301. https://doi.org/10.1063/5.0182083",
    "H.I. Imtiaz, Y.B. Zou, S.F. Mao, M.S.S. Khan, Z.J. Ding, Monte Carlo study of the electron emission yields of germanium, J. Appl. Phys. 137 (2025) 065105. https://doi.org/10.1063/5.0251814",
    "P. Guo, S.F. Mao, Y.B. Zou, T.F. Yang, H. Miao, Z.J. Ding, Monte Carlo simulation study on secondary electron yield of SiO_{2}, Results Phys. 58 (2024) 107472. https://doi.org/10.1016/j.rinp.2024.107472",
    "S.I. Feldman, D.M. Gay, M.W. Maimone, N.L. Schryer, A Fortran-to-C converter, Computing Science Technical Report No. 149, AT&T Bell Laboratories, Murray Hill, NJ, 1990.",
    "A. Zakai, Emscripten: an LLVM-to-JavaScript compiler, in: Proceedings of the ACM International Conference Companion on Object Oriented Programming Systems Languages and Applications (OOPSLA ’11), 2011, pp. 301–312. https://doi.org/10.1145/2048147.2048224",
    "A. Jablonski, F. Salvat, C.J. Powell, NIST Electron Elastic-Scattering Cross-Section Database, Version 5.0, NIST Standard Reference Database 64, National Institute of Standards and Technology, Gaithersburg, MD. https://srdata.nist.gov/srd64/ (accessed 29 October 2026); Users’ Guide: https://doi.org/10.6028/NIST.NSRDS.64-2023",
    f"ELSEPA WebAssembly test workflow (parity, features, output, server and browser tests and benchmarks), GitHub Actions run of {CI_DATE} on the version {VERSION} code. https://github.com/The-Studio-of-Sadiq/Electron-Scattering/actions/runs/{CI_RUN}",
]
for i, r in enumerate(refs, 1):
    B.append(para(f"[{i}] {r}", 20, after=80, ind=(500, 500)))

# ---------------------------------------------------------------- write
docp = os.path.join(work, "word", "document.xml")
x = open(docp, encoding="utf-8").read()
start = x.index("<w:body>") + len("<w:body>")
sect = x.rindex("<w:sectPr")
x = x[:start] + "".join(B) + x[sect:]
for pfx, uri in [("wp", "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"),
                 ("r", "http://schemas.openxmlformats.org/officeDocument/2006/relationships")]:
    if f"xmlns:{pfx}=" not in x[:3000]:
        x = x.replace("<w:document ", f'<w:document xmlns:{pfx}="{uri}" ', 1)
open(docp, "w", encoding="utf-8").write(x)

relp = os.path.join(work, "word", "_rels", "document.xml.rels")
r = open(relp, encoding="utf-8").read()
r = r.replace("</Relationships>", "".join(rels) + "</Relationships>")
open(relp, "w", encoding="utf-8").write(r)

ctp = os.path.join(work, "[Content_Types].xml")
c = open(ctp, encoding="utf-8").read()
if 'Extension="png"' not in c:
    c = c.replace("<Default Extension=\"rels\"", '<Default Extension="png" ContentType="image/png"/><Default Extension="rels"', 1)
open(ctp, "w", encoding="utf-8").write(c)

if os.path.exists(out):
    os.remove(out)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    ct = "[Content_Types].xml"
    z.write(os.path.join(work, ct), ct)
    for root, _, files in os.walk(work):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, work).replace(os.sep, "/")
            if arc != ct:
                z.write(full, arc)
shutil.rmtree(work)
left = sorted(set(re.findall(r"\b(?:CI_RUN_ID|ZENODO_ID|REF_VALUES|NATIVE_VALUES|NOT_IDENTICAL|CASE21_VALUES|B\d[NWR]|RATIO_RANGE|VERSION\b|CPU_MODEL)", "".join(B))))
print("wrote", out, "| figures:", imgs[0], "| unfilled CI placeholders:", left or "none")
