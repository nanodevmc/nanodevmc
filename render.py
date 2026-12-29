"""Generate README and both color schemes offline from snapshot.json."""
import json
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


def save(name, height, art):
    (OUT / f'{name}-{theme}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}">
<style>
text{{font-family:Arial,sans-serif;font-weight:bold;letter-spacing:-.05em}}
@media(prefers-reduced-motion:no-preference){{
.flight{{transform-box:fill-box;transform-origin:center;animation:fly 6s ease-in-out infinite}}
@keyframes fly{{0%,100%{{transform:translate(-3px,4px) rotate(2deg)}}50%{{transform:translate(4px,-6px) rotate(-3deg)}}}}
.wave{{animation:swell 8s ease-in-out infinite}}
@keyframes swell{{0%,100%{{transform:translateY(4px)}}50%{{transform:translateY(-5px)}}}}
.trail{{animation:drift 2s linear infinite}}
@keyframes drift{{to{{stroke-dashoffset:-26}}}}
.record{{transform-origin:683px 120px;animation:spin 8s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
}}
</style>
{art}
</svg>''')


def plane(x,y,scale):
    return f'''<g transform="translate({x} {y}) scale({scale})">
<g class="flight">
<path stroke="#e36636" stroke-width="1" fill="#fffbeb" d="M0 39 150 0 89 92 64 58Z"/>
<path fill="#ffb772" d="M64 58 150 0 48 53 45 80Z"/>
<path fill="#b44936" d="M45 80 64 58 71 68Z"/>
</g></g>'''


def draw(dark):
    sky, horizon, sun, ink = (('#1e2449','#fc7551','#ffdc91','#fff3dc') if dark
                               else ('#ffe6b4','#ffa363','#ff622d','#252340'))
    starscape = ''.join(f'<circle cx="{i*137%800}" cy="{i*i*17%155}" r="{.6+i%3*.35}" fill="white" opacity=".6"/>'
                        for i in range(1,55)) if dark else ''
    waves = ''.join(f'<path class="wave" style="animation-delay:-{i/5}s" d="M-5 {193+i*3} C180 {144+i*6} 290 {286-i*3} 470 {175+i*3} S670 {190-i*6} 810 {126+i*5}" fill="none" stroke="#ffd394" stroke-width="1.3"/>'
                    for i in range(16))
    save('intro',245,f'''
<defs><linearGradient id="sky" x2="0" y2="1">
<stop stop-color="{sky}"/><stop offset="1" stop-color="{horizon}"/></linearGradient></defs>
<rect width="800" height="245" fill="url(#sky)"/>
{starscape}
<circle cx="640" cy="142" r="105" fill="{sun}"/>
<path fill="#ff9860" d="M0 171 Q74 139 190 190 T458 169 L800 130V245H0"/>
<path fill="#ce5042" d="M0 181 Q107 152 255 198 T534 173 Q630 128 800 164 V245H0"/>
<path fill="#643650" d="M0 193 Q125 161 296 216 T570 183 Q720 109 800 142V245H0"/>
<path fill="#202344" d="M0 206 Q100 178 280 222 T569 204 Q718 140 800 162V245H0"/>
{waves}
<path class="trail" d="M355 230 Q450 223 600 90" fill="none" stroke="#fff4dd" stroke-width="2" stroke-dasharray="6 7"/>
{plane(571,43,.94)}
<text x="35" y="123" font-size="82" fill="{ink}">nanodevmc</text>''')
    for name, music in [('oxDesktop',False),('Caolis',True)]:
        bg = ('#243c40' if music else '#402331') if dark else ('#d4eee4' if music else '#ffe1cc')
        fc = ('#c4f7d9' if music else '#ffcca5') if dark else '#242543'
        if music:
            motif = '<circle cx="683" cy="120" r="180" fill="#121d31"/>'
            motif += ''.join(f'<circle cx="683" cy="120" r="{r}" fill="none" stroke="#426768" stroke-width="2"/>' for r in range(85,180,8))
            motif += '<circle cx="683" cy="120" r="72" fill="#92e2b9"/><circle cx="683" cy="120" r="13" fill="#121d31"/>'
            motif += '''<g class="record">
<circle cx="683" cy="120" r="141" fill="none" stroke="#bceadf" stroke-opacity=".22" stroke-width="54" stroke-dasharray="48 395"/>
<circle cx="683" cy="75" r="9" fill="#243c40"/>
</g>'''
        else:
            motif = '<circle cx="683" cy="120" r="180" fill="#ff662e"/>'+plane(544,48,1.58)
        save(name,240,f'''<rect width="800" height="240" fill="{bg}"/>
{motif}
<text x="38" y="150" font-size="89" fill="{fc}">{name}</text>''')
    colors = ['#303340' if dark else '#eeeae6','#ffcc99','#ff995e','#f56621','#c33c00']
    grid = ''.join(f'<rect x="{i//7*15+4}" y="{i%7*15}" width="12" height="12" rx="3" fill="{colors[int(level)]}"/>'
                   for i,(_,level) in enumerate(days[-364:]))
    save('activity',105,grid)


def picture(name,alt,width=100):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{OUT}/{name}-dark.svg"><img src="{OUT}/{name}-light.svg" width="{width}%" alt="{alt}"></picture>'


def cover(name,alt):
    return f'<a href="{BASE}/{name}">{picture(name,alt,49)}</a>'


def details(name,p):
    url = f'{BASE}/{name}'
    info = [f"**[{name}]({url})**", f"{stars[name]} stars"]
    if p['tag']:
        info.append(f"[{escape(p['tag'])}]({url}/releases/latest)")
    if p['downloads']:
        info.append(f"{p['downloads']:,} stable app package downloads")
    if p['run']:
        info.append(f"[CI {p['build']}]({p['run']})")
    info.append(f"[{p['date']}]({url}/commit/{p['sha']})")
    return ' · '.join(info)


for theme in ('light','dark'):
    draw(theme == 'dark')

total = sum(n for _,n in data['languages'])
languages = ', '.join(f'{lang} {n/total:.1%}' for lang,n in data['languages'][:7])
projects = '\n\n'.join(details(k,v) for k,v in data['projects'].items())
Path('README.md').write_text(f"""<!-- Generated by render.py -->
{picture('intro','nanodevmc')}

I’m a developer from Moscow. I build desktop and mobile apps in C++ and Go.
I’m especially interested in how motion and sound change the feel of an interface.

{cover('oxDesktop','oxDesktop — Telegram client')} {cover('Caolis','Caolis — Music player')}

**[oxDesktop]({BASE}/oxDesktop)** brings custom themes and privacy controls to Telegram on Windows and Linux. [See the interface](assets/nano/chat.png) or [join the community](https://t.me/oxDesktop).

**[Caolis]({BASE}/Caolis)** mixes local music with online discoveries on Windows and Android. Your listening history stays on your device. No account required.

<details>
<summary>Tools and other projects</summary>

**Languages**　C++, Go, Kotlin, TypeScript, Python. Currently learning Rust.

**Frameworks & UI**　Qt, Material Design 3, Electron, Nattive-Goland

**Tools**　Git, GitHub Actions, CMake, Android Studio

[dupfind]({BASE}/dupfind) finds duplicate files. [NanoDecompiler]({BASE}/NanoDecompiler) is my archived Java decompiler for Minecraft plugins and mods.

</details>

<details>
<summary>GitHub activity and releases</summary>

{picture('activity','Contribution calendar for the last 52 weeks')}

{data['total']:,} contributions in the year through {days[-1][0]}. Current streak {current} days, best {max(runs)} days. {sum(stars.values())} stars across {len(stars)} public repositories.

{projects}

Code by language, excluding forks — {languages}.

</details>

[Telegram](https://t.me/radoqi)　 [Email](mailto:nanodevmc@gmail.com)　 [All repositories]({BASE}?tab=repositories)
""")
