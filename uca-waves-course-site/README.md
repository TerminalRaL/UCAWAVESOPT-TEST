# UCA WAVES Course Site

A static website for the UCA WAVES opioid prevention, youth mental health, and family resilience course
(Wake County, NC). It has a home page, a welcome page, eight modules, a references page with numbered
citations, and an evidence-notes page. No frameworks and no database: plain HTML, CSS, and a little JavaScript.

## What's in this folder

| Path | What it is |
|---|---|
| `public/` | The finished website (this is what Netlify publishes) |
| `content/*.md` | The course text, one Markdown file per module, plus `references.md` and `notes.md` |
| `build.py` | Turns `content/` into the HTML pages in `public/` (needs only Python 3, no installs) |
| `netlify.toml` | Netlify settings (publish folder and security headers) |

## Before you publish: three quick edits

1. **Enrollment details.** Open `build.py` and change `ENROLL_TEXT` (near the top) to your session dates, location, and sign-up link.
2. **Site address (optional).** Set `SITE_URL` in `build.py` once you know your Netlify or custom domain, so link previews work.
3. **Verify flagged items.** The site's *Evidence notes* page (`notes.html`) lists what to confirm: program details (Water Eagles, NAMI Wake Young Minds Collective, SouthLight, El Futuro, NC Harm Reduction Coalition), phone numbers and hours in Module 7, and the theory citations to add. Re-check phone numbers before each session. If you don't want the notes page public, delete the "Evidence notes" link in the `FOOTER` section of `build.py` and remove `public/notes.html`.

## Change the content

1. Edit the Markdown in `content/` (for example `content/module-3.md`).
2. Run `python3 build.py` from this folder. It rewrites the files in `public/`.
3. Commit and push. Netlify redeploys automatically.

Writing tips: `### ` headings starting with 🎯, 📖, 🖥️, or 🤝 become the Objectives, Content, Slide outline, and Activity sections. Write citations as `[12]` and they link to the matching entry in `content/references.md`. Phone numbers are turned into tap-to-call links automatically.

## Put it on GitHub

```bash
cd uca-waves-course-site
git init
git add .
git commit -m "UCA WAVES course site"
git branch -M main
# create an empty repository on github.com first, then:
git remote add origin https://github.com/YOUR-ORG/YOUR-REPO.git
git push -u origin main
```

## Publish with Netlify

1. In Netlify choose **Add new site, then Import an existing project**, and pick your GitHub repository.
2. Build settings: **Publish directory** `public`, **Build command** left empty. (These are also set in `netlify.toml`.)
3. Select **Deploy**. You get a `*.netlify.app` address within a minute; rename it under Site configuration.
4. Optional custom domain: Domain management, then Add a domain, and follow Netlify's DNS steps.

Optional: if you would rather have Netlify rebuild from the Markdown on every push, set the build command to `python3 build.py`.

## Features

- Responsive, keyboard accessible, supports light and dark mode and reduced motion
- Course contents sidebar with progress saved in the visitor's own browser (no accounts, no tracking)
- Slide outlines collapse open and closed, and every page has a print button that opens them all
- Numbered citations link to the bibliography; each reference shows which modules cite it
- Crisis numbers (988, 911, Alliance Health) appear in the header and footer of every page
- Fonts load from Google Fonts with system fallbacks

## Notes

This course is an educational resource and not medical, legal, or mental health advice. Statistics are as of December 2026 and some are provisional; see the references and the evidence-notes page.
