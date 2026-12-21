#!/usr/bin/env python3
'''
Check, compile and zip one tailored CV.

Usage: build_cv.py <application-dir> [--max-pages N]

Expects <application-dir>/cv/main.tex. Writes <application-dir>/overleaf.zip and,
when a LaTeX compiler is installed, <application-dir>/cv.pdf.
Exit codes: 0 ok, 1 something to fix, 2 no LaTeX compiler (zip still written).
'''

from typing import Optional
from pathlib import Path
import subprocess
import argparse
import tempfile
import zipfile
import shutil
import sys
import re


SOURCE_SUFFIXES = {".tex", ".sty", ".cls", ".bib", ".png", ".jpg", ".jpeg", ".pdf"}


def strip_comments(text: str) -> str:

    '''
    It removes the LaTeX comments from a text, keeping the escaped \\% signs.

    Parameters
    ----------
     text:str
      The LaTeX source to clean

    Outputs
    -------
     text:str
      The source without comments
    '''

    return re.sub(r"(?<!\\)%.*", "", text)


def included_files(cv: Path) -> tuple[list[Path], list[Path]]:

    '''
    It collects main.tex and every file it includes through \\input or \\include, following nested ones.

    Parameters
    ----------
     cv:Path
      The folder containing main.tex

    Outputs
    -------
     tuple[list[Path], list[Path]]
      The files found and the files that are referenced but missing
    '''

    todo, seen, missing = [cv / "main.tex"], [], []

    while todo:
    
        path = todo.pop(0)
    
        if path in seen:
            continue
    
        if not path.is_file():
            missing.append(path)
            continue
    
        seen.append(path)
        body = strip_comments(path.read_text(encoding="utf-8"))
    
        for name in re.findall(r"\\(?:input|include)\{([^}]+)\}", body):
            todo.append(cv / (name if name.endswith(".tex") else name + ".tex"))
    
    return seen, missing


def find_placeholders(files: list[Path], cv: Path) -> list[str]:

    '''
    It searches the files for @@placeholders@@ that are still unfilled, ignoring comments.

    Parameters
    ----------
     files:list[Path]
      The LaTeX files to check

     cv:Path
      The folder used to shorten the reported paths

    Outputs
    -------
     found:list[str]
      One 'file:line: placeholder' entry for each match
    '''

    found = []

    for path in files:    
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in re.findall(r"@@.*?@@", strip_comments(line)):
                found.append(f"{path.relative_to(cv)}:{number}: {match}")

    return found


def compile_pdf(cv: Path, out: Path) -> Optional[str]:

    '''
    It compiles main.tex with tectonic or, if not installed, with latexmk and pdflatex.

    Parameters
    ----------
     cv:Path
      The folder containing main.tex

     out:Path
      The folder where the PDF and the log are written

    Outputs
    -------
     log:Optional[str]
      The LaTeX log, or None when no compiler is installed

    Raises
    ------
     SystemExit
      If LaTeX does not compile
    '''

    if shutil.which("tectonic"):
        command = ["tectonic", "--keep-logs", "--outdir", str(out), "main.tex"]
    
    elif shutil.which("latexmk") and shutil.which("pdflatex"):
        command = ["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", f"-outdir={out}", "main.tex"]
    
    else:
        return None
    
    result = subprocess.run(command, cwd = cv, stdout = subprocess.PIPE, stderr = subprocess.STDOUT)
    
    if result.returncode != 0:
        print(result.stdout.decode("utf-8", "replace")[-3000:])
        sys.exit("ERROR: LaTeX did not compile")
    
    # TeX wraps log lines at 79 characters, which can split a message, so join them.
    return (out / "main.log").read_text(encoding = "utf-8", errors = "replace").replace("\n", "")


def parse_args() -> argparse.Namespace:

    '''
    It reads the command line arguments.

    Parameters
    ----------
     None

    Outputs
    -------
     args:argparse.Namespace
      The application folder and the maximum number of pages
    '''

    parser = argparse.ArgumentParser()
    parser.add_argument("application", type = Path)
    parser.add_argument("--max-pages", type = int, default = 1)

    return parser.parse_args()


def check_sources(cv: Path) -> None:

    '''
    It stops the build if the LaTeX project has missing files or unfilled placeholders.

    Parameters
    ----------
     cv:Path
      The folder containing main.tex

    Outputs
    -------
     None

    Raises
    ------
     SystemExit
      If a file is missing or a placeholder is unfilled
    '''

    files, missing = included_files(cv)

    if missing:
        sys.exit("ERROR: missing files: " + ", ".join(str(p) for p in missing))

    placeholders = find_placeholders(files, cv)

    if placeholders:
        print("\n".join(placeholders))
        sys.exit("ERROR: unfilled template placeholders")


def write_zip(cv: Path, archive: Path) -> None:

    '''
    It zips the LaTeX sources, ready to be uploaded to Overleaf.

    Parameters
    ----------
     cv:Path
      The folder containing the sources

     archive:Path
      The zip file to write

    Outputs
    -------
     None
    '''

    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(cv.rglob("*")):
            if path.is_file() and path.suffix.lower() in SOURCE_SUFFIXES:
                z.write(path, path.relative_to(cv))

    print(f"Zip File: {archive}")


def build_pdf(cv: Path, pdf: Path) -> str:

    '''
    It compiles the project in a temporary folder and keeps only the PDF.

    Parameters
    ----------
     cv:Path
      The folder containing main.tex

     pdf:Path
      The PDF file to write

    Outputs
    -------
     log:str
      The LaTeX log

    Raises
    ------
     SystemExit
      If LaTeX does not compile, or with code 2 if no compiler is installed
    '''

    with tempfile.TemporaryDirectory() as tmp:

        log = compile_pdf(cv, Path(tmp))

        if log is None:
            print("NO COMPILER: PDF and page count not checked. Install one with `brew install tectonic` or upload the zip to Overleaf.")
            sys.exit(2)

        shutil.copy(Path(tmp) / "main.pdf", pdf)

    print(f"PDF File: {pdf}")

    return log


def check_margins(log: str) -> None:

    '''
    It warns about the lines that run more than 2pt past the margin.

    Parameters
    ----------
     log:str
      The LaTeX log

    Outputs
    -------
     None
    '''

    overfull = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log)
    wide = [float(w) for w in overfull if float(w) > 2]

    if wide:
        print(f"WARNING: {len(wide)} line(s) run past the margin, worst by {max(wide)}pt")


def check_pages(log: str, max_pages: int) -> None:

    '''
    It stops the build if the PDF has more pages than allowed.

    Parameters
    ----------
     log:str
      The LaTeX log

     max_pages:int
      The maximum number of pages

    Outputs
    -------
     None

    Raises
    ------
     SystemExit
      If the page count cannot be read or is over the maximum
    '''

    pages = re.search(r"Output written on .*?\((\d+) pages?", log)

    if not pages:
        sys.exit("ERROR: could not read the page count from the log")

    count = int(pages.group(1))
    print(f"pages: {count} (maximum {max_pages})")

    if count > max_pages:
        sys.exit("ERROR: too long, cut content")


def main() -> None:

    '''
    It checks, zips and compiles one application, then verifies its layout.

    Parameters
    ----------
     None

    Outputs
    -------
     None

    Raises
    ------
     SystemExit
      With code 1 if something needs fixing, or 2 if no LaTeX compiler is installed
    '''

    args = parse_args()
    app = args.application.resolve()
    cv = app / "cv"

    check_sources(cv)
    write_zip(cv, app / "overleaf.zip")
    log = build_pdf(cv, app / "cv.pdf")
    check_margins(log)
    check_pages(log, args.max_pages)


if __name__ == "__main__":
    main()