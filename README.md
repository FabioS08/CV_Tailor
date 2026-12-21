# CV Tailor 🪡

> **A Claude Code workflow that turns one stored profile into a one-page LaTeX CV tailored to each job offer, with a PDF, an Overleaf-ready zip and fit notes for the interview.**

![Status](https://img.shields.io/badge/Status-Active-success)
![Python](https://img.shields.io/badge/Python-3-brightgreen)
![LaTeX](https://img.shields.io/badge/LaTeX-pdfLaTeX_|_XeLaTeX_|_LuaLaTeX-blue)
![Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-purple)
![Exports](https://img.shields.io/badge/Exports-PDF_|_Overleaf_zip-orange)

---

### *One profile to rule them all, one profile to find them, one profile to tailor them all, and in LaTeX bind them.*

<p align="center">
  <img src="assets/demo.gif" alt="CV Tailor in four steps: paste a job offer, match each requirement to evidence in your profile, get a one-page tailored CV, and receive cv.pdf, overleaf.zip, notes.md and offer.md" width="100%">
</p>

Rewriting a CV for every application is slow, and it is easy to drift: a skill gets inflated here, a date gets rounded there, and then you have to defend it in the interview.

**CV Tailor** keeps everything known about you in a single fact file, with a source next to every line, and builds each CV only from it:

- 🎯 **Tailored, not invented:** Claude chooses, orders and words true facts so the ones the offer cares about are seen first. It never adds a skill, number, date or title your profile does not support.
- 🧾 **Ready to send:** every application gets a compiled `cv.pdf`, an `overleaf.zip` and the full text of the offer, saved before it is taken down.
- 🧭 **Honest fit notes:** a `notes.md` maps each requirement to your evidence (covered, partly covered, missing) and lists what to prepare for the interview.
- 🤖 **ATS-friendly:** single-column LaTeX with real text, no icons or tables for content, so applicant tracking systems read it in the right order.


## ⛓️ Table of Contents

1. [Repository Structure](#-repository-structure)
2. [Getting Started](#-getting-started)
3. [Tailoring a CV to an Offer](#-tailoring-a-cv-to-an-offer)
4. [Editing and Rebuilding](#-editing-and-rebuilding)
5. [Keeping the Profile Up to Date](#-keeping-the-profile-up-to-date)
6. [The LaTeX Template](#-the-latex-template)
7. [Privacy](#-privacy)
8. [Dependencies & Requirements](#-dependencies--requirements)


## 🗼 Repository Structure

<details>
<summary><b>Visualize Repository Structure</b></summary>
<br>

```text
CV_Tailor/
├── README.md
├── assets/
│   └── demo.gif                       # The animation at the top of this README
├── .gitignore                         # Keeps profile/ contents and applications/ out of git
├── .claude/
│   └── skills/
│       └── tailor-cv/
│           ├── SKILL.md               # The workflow Claude Code follows
│           └── scripts/
│               └── build_cv.py        # Checks placeholders, compiles, counts pages, zips
│
├── profile/                           # Who you are (git-ignored except the example)
│   ├── links.example.md               # Blank copy of links.md to start from
│   ├── links.md                       # LinkedIn, GitHub, website + preferences
│   ├── facts.md                       # Every known fact about you, each with its source
│   └── sources/                       # Your current CV, LinkedIn PDF export, anything else
│
├── template/                          # Base LaTeX CV, copied for every application
│   ├── main.tex                       # Section order (one \input per section)
│   ├── cvstyle.sty                    # Fonts, colours, layout and CV macros
│   └── sections/
│       ├── header.tex
│       ├── summary.tex
│       ├── experience.tex
│       ├── projects.tex
│       ├── education.tex
│       ├── skills.tex
│       ├── publications.tex           # Optional
│       ├── extras.tex                 # Optional
│       └── privacy-it.tex             # Optional: Italian GDPR clause
│
└── applications/                      # One folder per offer (git-ignored)
    └── <date>_<company>_<role>/
        ├── offer.md                   # Full offer text, URL and date
        ├── cv/                        # The tailored LaTeX project
        ├── cv.pdf                     # Compiled CV
        ├── overleaf.zip               # Upload to Overleaf as a new project
        └── notes.md                   # Requirements vs. evidence, interview prep
```

</details>


## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/FabioS08/CV_Tailor.git
cd CV_Tailor
```

### 2. Install a LaTeX Compiler (Recommended)

```bash
brew install tectonic
```
*(A TeX distribution with `latexmk` and `pdflatex` works too.)*

> 💡 **No compiler?** You still get `overleaf.zip`: upload it to Overleaf to compile there. The PDF and the page count just won't be checked locally.

### 3. Fill In Your Links and Preferences

```bash
cp profile/links.example.md profile/links.md
```

Open `profile/links.md` and add your LinkedIn, GitHub and website, then set your preferences: CV language, maximum pages, relocation, work permit, target roles, things never to mention, and whether to add the Italian privacy clause.

### 4. Add Your Sources

Drop your current CV (PDF or `.tex`) into `profile/sources/`. Add anything else that describes your work.

> 💡 **LinkedIn:** LinkedIn blocks automated reading, so export your profile as a PDF instead: on your own profile page, click **More** (or **Resources**) → **Save to PDF**, and put the file in `profile/sources/`.

### 5. Build Your Profile

Open the folder in Claude Code and ask:

```text
Set up my profile
```

Claude reads every file in `profile/sources/`, your website and your public GitHub repositories, and writes `profile/facts.md`. When two sources disagree on a date, title or number, it lists the conflict for you to settle instead of picking one.

> 💡 **Read `facts.md` once.** Every line of every CV comes from it, so this is the one place to correct a fact.


## 🎯 Tailoring a CV to an Offer

In Claude Code, paste the job offer text or its URL. That's it: the `tailor-cv` skill starts on its own (or run `/tailor-cv` explicitly).

Claude will:

1. **Save the offer** to `applications/<date>_<company>_<role>/offer.md`.
2. **Match** each requirement to your strongest evidence in `facts.md`.
3. **Ask** in one message about anything important that may be true but isn't in your profile, and save your answers to `facts.md`.
4. **Choose the structure** for the role (e.g. Education first for a research residency, Projects above Experience when they are stronger evidence).
5. **Write, build and check** the CV, then compare every line against `facts.md`.
6. **Report** how well you fit, the real gaps, and the links to the PDF, zip and folder.

> 💡 **Job site only shows a login page?** Paste the offer text instead. Claude won't guess requirements from a partial page.

> ⚠️ **Read `notes.md` before sending.** It tells you which requirements are only partly covered or missing, and what to prepare for the interview.


## ✏️ Editing and Rebuilding

Ask for changes in the same Claude Code conversation, or edit the files in `applications/<folder>/cv/sections/` yourself, then rebuild:

```bash
python3 .claude/skills/tailor-cv/scripts/build_cv.py applications/<folder> --max-pages 1
```

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `application` | Positional | *None* | Application folder containing `cv/main.tex`. |
| `--max-pages` | Integer | `1` | Fails if the compiled CV is longer than this. |

The script stops on unfilled `@@placeholders@@`, missing `\input` files, LaTeX errors and too many pages, and warns about lines that run past the margin.

| Exit Code | Meaning |
| :--- | :--- |
| `0` | `cv.pdf` and `overleaf.zip` written, page count OK |
| `1` | Something to fix (printed above the error) |
| `2` | No LaTeX compiler found: `overleaf.zip` written, PDF not checked |

> 💡 **Correcting a fact?** Fix it in `profile/facts.md` too, so the next CV gets it right.


## 🔄 Keeping the Profile Up to Date

After a new job, project or CV, add the new files to `profile/sources/` (or just tell Claude what changed) and ask it to refresh your profile. Facts you gave in conversation, marked `(user, <date>)` in `facts.md`, are kept.


## 🧩 The LaTeX Template

`template/main.tex` defines the section order: one `\input` line per section. `publications`, `extras` and `privacy-it` are commented out and switched on only when an offer needs them. Each application works on its own copy, so `template/` stays untouched.

Macros from [`template/cvstyle.sty`](template/cvstyle.sty):

| Macro | Use |
| :--- | :--- |
| `\cvheader{Name}{Headline}{Contacts}` | Name and headline on the left, contacts on the right. Separate items with `\cvsep`, break lines with `\\` |
| `\cvjob{Role}{Company}{Dates}` | Jobs and degrees, shown as "Role @Company" |
| `\cventry{Title}{Organisation, place}{Dates}` | Other entries |
| `\cvproject{Name}{Technologies}{Link or date}` | Projects |
| `\cvpub{Authors}{Title}{Venue, year}{Link}` | Papers (put your own name in `\textbf`) |
| `\cvskill{Group}{Skills}` | One line of the Skills section |

> 💡 **Changing the look:** edit `template/cvstyle.sty` to restyle every future CV. Existing applications keep the style they were built with. Before changing the font, check that text copied from the PDF keeps plain hyphens (see the comment in the file), or keyword searches can miss words like "scikit-learn".


## 🔒 Privacy

Your profile and applications hold personal data, so `.gitignore` keeps `profile/links.md`, `profile/facts.md`, `profile/sources/*` and `applications/*` out of git. Only the workflow, the template and `links.example.md` are committed.

> 💡 **Want them backed up?** If the GitHub repository is private, delete the first block of `.gitignore`.


## 📦 Dependencies & Requirements

- **[Claude Code](https://claude.com/claude-code)**, opened in this folder
- **Python 3** (standard library only)
- **A LaTeX compiler** (optional): [`tectonic`](https://tectonic-typesetting.github.io/), or `latexmk` + `pdflatex`
- **[Overleaf](https://www.overleaf.com/)** (optional): **New Project** → **Upload Project** with `overleaf.zip`
