# Dr. Jasti S. Chowdary — academic website

Website of **Dr. Jasti S. Chowdary**, Scientist F, Indian Institute of Tropical Meteorology (IITM), Pune.
Live at **https://jastischowdary.github.io/** (repository `JastiSChowdary/JastiSChowdary.github.io`, GitHub Pages, branch `main`, folder `/`).

Design: layout, colours and scripts reused from [mahendranimmakanti.github.io](https://mahendranimmakanti.github.io) (Bootstrap 5).
Hero background: NASA GEOS-5 cloud simulation, NASA/GSFC Scientific Visualization Studio (public domain).

## Content sources
| Content | Source |
|---|---|
| Profile, career, education, awards, students, 136 articles, book, chapters | [IITM scientist profile](https://www.tropmet.res.in/91-Jasti%20S.%20Chowdary-scientist_detail), last updated 18 Dec 2026 |
| ORCID | [0000-0003-4300-7715](https://orcid.org/0000-0003-4300-7715) |
| Portrait `assets/photo.jpg` | IITM profile photo (223 × 303 px; replace with a larger one if available) |

All 126 DOIs (121 articles + 5 chapters) were checked against the doi.org registry on 20 Dec 2026.

## Structure
```
index.html              the page; blocks between BUILD markers are generated
css/style.css           shared design (copied unchanged)
css/jsc.css             additions for this site
js/main.js              navbar, scroll effects, hero video (shared design)
js/pubs.js              publication search and year filter
data/publications.json  articles and book chapters   <- edit this to add a paper
data/students.json      Ph.D. and project students
data/iitm_raw.json      raw parse of the IITM page (provenance only)
scripts/build.py        writes the generated blocks into index.html
scripts/test_site.py    23 headless-browser checks
```

## Add a paper
1. Add an entry at the top of `articles` in `data/publications.json`
   (`n` = next number, `year`, `citation`, `doi`).
2. `python3 scripts/build.py --check`
3. Optional: `python3 scripts/test_site.py` (needs `pip install playwright`; uses installed Chrome)
4. Commit and push. The site updates in about a minute.
