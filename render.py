"""Generate README and both color schemes offline from snapshot.json."""
import json
from base64 import b64encode
from itertools import groupby
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path('assets/nano')
BASE = 'https://github.com/nanodevmc'
data = json.loads(Path('snapshot.json').read_text())
stars = data['stars']
days = data['days']
runs = [len(list(group)) if active else 0
        for active, group in groupby(days, lambda day: day[1] != '0')]
current = runs[-1] or (runs[-2] if days[-2][1] != '0' else 0)


def image(name, x, y, w, h):
    payload = b64encode((OUT / name).read_bytes()).decode()
    mime = 'svg+xml' if name.endswith('.svg') else 'png'
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/{mime};base64,{payload}"/>'


def label(x, y, value, size, color, weight=600):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>'


def panel(name, height, bg, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}">
<style>
text{{font-family:Arial,sans-serif}}
@media (prefers-reduced-motion:no-preference){{
.spin{{animation:turn 45s linear infinite;transform-origin:697px 110px}}
.line{{animation:cycle 16s infinite}}
@keyframes turn{{to{{transform:rotate(360deg)}}}}
@keyframes cycle{{0%,21%{{opacity:1}}24%,99%{{opacity:0}}100%{{opacity:1}}}}
}}
</style>
<rect width="800" height="{height}" rx="36" fill="{bg}"/>
{content}
</svg>
'''
    (OUT / f'{name}-{theme}.svg').write_text(svg)


def draw(dark):
    ink, bg, orange, purple = (('#fff3ed','#241a18','#ffab76','#cebaff') if dark
                               else ('#311b12','#ffede2','#9e3400','#5b3498'))
    petals = ''.join(f'<rect x="675" y="-25" width="44" height="135" rx="22" transform="rotate({a} 697 110)"/>'
                     for a in range(0, 360, 20))
    lines = ['Building expressive desktop apps.', 'Making music more personal.',
             'Exploring the details of UI.', 'Turning ideas into open source.']
    slogans = ''.join(f'<g class="line" opacity="{int(i==0)}" style="animation-delay:{4*i-16}s">{label(38,181,s,29,ink,400)}</g>'
                      for i,s in enumerate(lines))
    panel('intro',220,bg,f'''
<g class="spin" fill="#ff7026">{petals}</g>
<circle cx="697" cy="110" r="77" fill="#cf3700"/>
{label(654,130,'nd',66,'white',800)}
{label(40,52,"Hi, I’m",28,orange)}
{label(35,128,"nanodevmc",76,ink,800)}
{slogans}''')
    panel('oxDesktop',240,bg,f'''
{image('delta.png',24,23,88,88)}
{label(125,82,'oxDesktop',46,ink)}
{label(36,155,'Telegram client',30,orange)}
{label(36,201,'Windows  /  Linux',25,ink,400)}
<rect x="418" y="16" width="366" height="310" rx="22" fill="#ff7635"/>
{image('chat.png',430,28,342,274)}''')
    panel('Caolis',240,'#211d31' if dark else '#f0eaff',f'''
{image('caolis.svg',28,24,84,84)}
{label(125,82,'Caolis',46,ink)}
{label(36,155,'Music player',30,purple)}
{label(36,201,'Windows  /  Android',25,ink,400)}
<rect x="418" y="16" width="366" height="208" rx="28" fill="#17191a"/>
{label(448,61,'MY WAVE',22,'#dcff84')}
{''.join(f'<rect x="{448+i*10}" y="{117-h/2}" width="6" height="{h}" rx="3" fill="{color}"/>' for i,h in enumerate([20,34,52,43,22,18,40,64,78,50,24,30,48,36,22,34,58,66,42,18,30,48,32,14,24,42,54,30,20,16,10]) for color in ['#dcff84' if i<17 else '#aa96e4'])}
<path fill="#dcff84" d="M449 174v26l22-13Z"/>
{label(495,195,'Player concept',22,'#ede5ff',400)}''')
    palette = [('#443431' if dark else '#eed8cd'),'#ffcb9f','#ff995e','#f56621','#c33c00']
    grid = ''.join(f'<rect x="{36+i//7*28}" y="{120+i%7*20}" width="24" height="16" rx="5" fill="{palette[int(level)]}"/>'
                   for i,(_,level) in enumerate(days[-182:]))
    values = [(f"{data['total']:,}",'Contributions'),(sum(stars.values()),'Stars'),
              (len(stars),'Repos'),(current,'Streak'),(max(runs),'Best')]
    metrics = ''.join(label(x,56,v,38,ink)+label(x,91,k,23,orange)
                      for x,(v,k) in zip([36,260,390,525,675],values))
    colors = ['#ff7839','#cebaff','#69cafa','#73dbbe','#ffb8ce','#b4c6ff','#ffdb85']
    bar = ''
    x = 36
    for (_,count),color in zip(data['languages'],colors):
        width = 728 * count / total
        bar += f'<rect x="{x:.2f}" y="276" width="{width:.2f}" height="10" fill="{color}"/>'
        x += width
    panel('activity',310,bg,metrics+grid+bar)


def picture(name, alt):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{OUT}/{name}-dark.svg"><img src="{OUT}/{name}-light.svg" width="100%" alt="{alt}"></picture>'


def card(name, description):
    p = data['projects'][name]
    url = f'{BASE}/{name}'
    info = [f"★ {stars[name]}"]
    if p['tag']:
        info.append(f"[{p['tag']}]({url}/releases/latest)")
    else:
        info.append('In development')
    if p['downloads']:
        info.append(f"{p['downloads']:,} downloads")
    if p['run']:
        info.append(f"[CI · {p['build']}]({p['run']})")
    info.append(f"[Updated {p['date']}]({url}/commit/{p['sha']})")
    return f"""<a href="{url}">{picture(name,name)}</a>

{description}

{' · '.join(info)}"""


total = sum(n for _, n in data['languages'])
for theme in ('light', 'dark'):
    draw(theme == 'dark')

languages = ' · '.join(f'{lang} {n/total:.1%}' for lang,n in data['languages'][:7])
Path('README.md').write_text(f"""<!-- Generated by render.py -->
{picture('intro','Hi, I’m nanodevmc. I build desktop and mobile apps.')}

<p align="center"><a href="https://t.me/radoqi">Telegram</a>　·　<a href="mailto:nanodevmc@gmail.com">Email</a>　·　<a href="#featured-projects">Projects</a></p>

I'm a developer from Moscow building desktop and mobile apps. I like Material Design, playful motion and small details that make an interface feel natural. Right now I'm working on **oxDesktop** and **Caolis** and exploring Rust.

## Featured projects

{card('oxDesktop',f'**[oxDesktop]({BASE}/oxDesktop)** · An unofficial Telegram client for Windows and Linux with custom themes, chat controls and privacy tools. Built with C++ and Qt. [Community](https://t.me/oxDesktop) · [Full screenshot](assets/nano/chat.png)')}

{card('Caolis',f'**[Caolis]({BASE}/Caolis)** · An account-free music player for Windows and Android with a shared Go core. Mix local tracks with online discoveries while keeping listening history on your device.')}

### Other projects

- [dupfind]({BASE}/dupfind) — a Go utility for finding duplicate files.
- [NanoDecompiler]({BASE}/NanoDecompiler) — a C++20 Java decompiler for Minecraft plugins and mods. *Archived.*

## Technologies

🟠 **Languages**　C++ · Go · Kotlin · TypeScript · Python · Rust

🟣 **Frameworks & UI**　Qt · Material Design 3 · Electron · Nattive-Goland

🔵 **Tools**　Git · GitHub Actions · CMake · Android Studio

🟢 **Platforms**　Windows · Linux · Android

## GitHub activity

{picture('activity',f"{data['total']} contributions, {sum(stars.values())} stars, {len(stars)} repositories. Current streak {current} days, best {max(runs)} days.")}

Annual totals for contributions and streaks · Last 26 weeks shown through {days[-1][0]}.

**Code by language** · Public repositories excluding forks

{languages}

---

<p align="center"><a href="{BASE}?tab=repositories">Explore all repositories ↗</a><br><sub>Made with 🧡 by nanodevmc</sub></p>
""")
