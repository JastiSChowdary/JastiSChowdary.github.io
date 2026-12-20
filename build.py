#!/usr/bin/env python3
"""Fill the generated blocks of index.html from data/*.json.

Usage (from the repository root):
    python3 scripts/build.py            # first run also creates data/publications.json from data/iitm_raw.json
    python3 scripts/build.py --check    # build, then verify counts and DOIs; exit 1 on any problem

Sources
  data/iitm_raw.json     raw text parsed from the IITM scientist profile (18 Dec 2026). Kept for provenance.
  data/publications.json cleaned journal articles + book chapters. Edit THIS file to add a paper.
  data/students.json     Ph.D. and project students (from the same IITM profile).

Every block in index.html sits between <!-- BUILD:name --> and <!-- /BUILD:name -->.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'

# Typos on the source page, fixed for display. (Nothing else in a citation is changed.)
FIXES = [(r'\bdio:\s*', 'DOI: '), (r'\bChowdry\b', 'Chowdary'), (r'\bPerakh\b', 'Parekh'),
         (r'(\w)(https?):\s*//', r'\1. \2://'), (r'https?:\s*//\s*doi\.org/\s*', 'https://doi.org/'), (r'\s+', ' ')]
# Name variants used for Dr. Chowdary in the citations; bolded in the list.
NAME = re.compile(r'(Chowdary,?\s*J\.?\s*S\.?|J\.\s*S[.,]?\s*,?\s*Chowdary|Chowdary\s+J\.?\s*S\b\.?|Chowdary\s+JS\b|'
                  r'Jasti\s+S\.?\s*Chowdary|Chowdary\s+J\.)')


def clean(t):
    for pat, rep in FIXES:
        t = re.sub(pat, rep, t)
    return t.strip()


def make_publications():
    """Create data/publications.json once, from the raw IITM parse."""
    raw = json.loads((DATA / 'iitm_raw.json').read_text())
    arts = [{'n': p['n'], 'year': p['year'], 'citation': clean(p['text']), 'doi': p['doi']}
            for p in sorted(raw['articles'], key=lambda p: -p['n'])]
    chaps = []
    for c in raw['chapters']:
        m = re.match(r'^(\d+)\.\s*(.*)', c)
        text = clean(m.group(2))
        d = re.search(r'10\.\d{4,9}/[^\s,;]+', text)
        chaps.append({'n': int(m.group(1)), 'citation': text, 'doi': d.group(0).rstrip('.)') if d else None})
    out = {'source': 'IITM scientist profile, https://www.tropmet.res.in/91-Jasti%20S.%20Chowdary-scientist_detail (last updated 18 Dec 2026)',
           'note': 'Year = the year heading the article is listed under on the source page. Citation text kept as given there, with typos in FIXES corrected.',
           'articles': arts, 'chapters': sorted(chaps, key=lambda c: -c['n'])}
    (DATA / 'publications.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def cite_html(c):
    s = html.escape(c['citation'], quote=False)
    s = NAME.sub(lambda m: f'<strong>{m.group(0)}</strong>', s)
    if c.get('doi'):
        url = 'https://doi.org/' + c['doi']
        s += f' <a class="jsc-doi" href="{html.escape(url)}" target="_blank" rel="noopener"><i class="fas fa-link"></i> DOI</a>'
    return s


def build():
    pf = DATA / 'publications.json'
    pubs = json.loads(pf.read_text()) if pf.exists() else make_publications()
    st = json.loads((DATA / 'students.json').read_text())
    arts = pubs['articles']
    years = sorted({a['year'] for a in arts})

    blocks = {}
    blocks['count'] = str(len(arts))
    blocks['stats'] = (
        f'        <span class="pub-stat">Journal articles: <strong>{len(arts)}</strong></span>\n'
        f'        <span class="pub-stat-sep">|</span>\n'
        f'        <span class="pub-stat">Years: <strong>{years[0]}&ndash;{years[-1]}</strong></span>\n'
        f'        <span class="pub-stat-sep">|</span>\n'
        f'        <span class="pub-stat">Edited book: <strong>1</strong></span>\n'
        f'        <span class="pub-stat-sep">|</span>\n'
        f'        <span class="pub-stat">Book chapters: <strong>{len(pubs["chapters"])}</strong></span>')
    blocks['pubs'] = '\n'.join(
        f'        <li value="{a["n"]}" data-year="{a["year"]}">{cite_html(a)}</li>' for a in arts)
    blocks['chapters'] = '\n'.join(f'            <li>{cite_html(c)}</li>' for c in pubs['chapters'])

    def rows(lst, cols):
        return '\n'.join('            <tr>' + ''.join(f'<td>{html.escape(str(s.get(c, "")))}</td>' for c in cols) + '</tr>' for s in lst)
    blocks['students'] = f'''      <h5 class="pub-subheading fade-in">Ph.D. Awarded</h5>
      <div class="table-responsive fade-in"><table class="table jsc-table">
        <thead><tr><th>Student</th><th>Thesis</th><th>University</th><th>Awarded</th><th>Guide(s)</th><th>Now</th></tr></thead>
        <tbody>
{rows(st["phd_awarded"], ["name", "thesis", "university", "date", "guides", "now"])}
        </tbody></table></div>
      <h5 class="pub-subheading fade-in">Ph.D. Ongoing</h5>
      <div class="table-responsive fade-in"><table class="table jsc-table">
        <thead><tr><th>Student</th><th>Thesis</th><th>University</th><th>Role</th></tr></thead>
        <tbody>
{rows(st["phd_ongoing"], ["name", "thesis", "university", "role"])}
        </tbody></table></div>
      <h5 class="pub-subheading fade-in">Master&rsquo;s and Project Students</h5>
      <div class="table-responsive fade-in"><table class="table jsc-table">
        <thead><tr><th>Student</th><th>Institution (project area)</th><th>Degree</th><th>Year</th></tr></thead>
        <tbody>
{rows(st["project"], ["name", "institution", "degree", "year"])}
        </tbody></table></div>'''

    idx = ROOT / 'index.html'
    page = idx.read_text()
    for name, body in blocks.items():
        pat = re.compile(rf'(<!-- BUILD:{name} -->)(.*?)(<!-- /BUILD:{name} -->)', re.S)
        if len(pat.findall(page)) != 1:
            sys.exit(f'marker BUILD:{name} must appear exactly once in index.html')
        sep = '' if name == 'count' else '\n'
        page = pat.sub(lambda m: m.group(1) + sep + body + sep + m.group(3), page)
    idx.write_text(page)
    return pubs, st


def check(pubs, st):
    problems = []
    ns = [a['n'] for a in pubs['articles']]
    if sorted(ns) != list(range(1, max(ns) + 1)):
        problems.append('article numbers are not a complete 1..N sequence')
    for a in pubs['articles']:
        if a['doi'] and not re.fullmatch(r'10\.\d{4,9}/\S+', a['doi']):
            problems.append(f'bad DOI on #{a["n"]}: {a["doi"]}')
        if not NAME.search(a['citation']):
            problems.append(f'#{a["n"]}: Chowdary not found in author list')
    page = (ROOT / 'index.html').read_text()
    if page.count('<li value=') != len(ns):
        problems.append('rendered article count differs from data')
    print(f'{len(ns)} articles, {sum(1 for a in pubs["articles"] if a["doi"])} with DOI, '
          f'{len(pubs["chapters"])} chapters, {len(st["phd_awarded"])} PhD awarded, {len(st["project"])} project students')
    for p in problems:
        print('PROBLEM:', p)
    return not problems


if __name__ == '__main__':
    pubs, st = build()
    if '--check' in sys.argv and not check(pubs, st):
        sys.exit(1)
