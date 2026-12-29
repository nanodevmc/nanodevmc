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


def save(name, height, art, x=0):
    (OUT / f'{name}-{theme}.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="{x} 0 800 {height}">
<style>
text{{font-family:Arial,sans-serif;font-weight:bold;letter-spacing:-.05em}}
@media(prefers-reduced-motion:no-preference){{
.flight{{transform-box:fill-box;transform-origin:center;animation:fly 6s ease-in-out infinite}}
@keyframes fly{{0%,100%{{transform:translate(-16px,16px) rotate(2deg)}}50%{{transform:translate(17px,-14px) rotate(-3deg)}}}}
.wave{{animation:swell 8s ease-in-out infinite}}
@keyframes swell{{0%,100%{{transform:translateY(4px)}}50%{{transform:translateY(-5px)}}}}
.trail{{animation:drift 2s linear infinite}}
@keyframes drift{{to{{stroke-dashoffset:-26}}}}
.record{{transform-origin:0px 0px;animation:spin 4s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
}}
</style>
{art}
</svg>''')





def emblem(file, x, y, size):
    mime = 'png' if file.endswith('.png') else 'svg+xml'
    src = b64encode((OUT / file).read_bytes()).decode()
    return f'<image opacity=".96" x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/{mime};base64,{src}"/>'


def plane(x,y,scale):
    return f'''<g transform="translate({x} {y}) scale({scale})">
<g class="flight">
<path stroke="#e36636" stroke-width="1" fill="#fffbeb" d="M0 39 150 0 89 92 64 58Z"/>
<path fill="#ffb772" d="M64 58 150 0 48 53 45 80Z"/>
<path fill="#b44936" d="M45 80 64 58 71 68Z"/>
</g></g>'''


def airshow():
    # One outbound and one return pass per track. Change paths off screen.
    routes = [
        ('M530 330 Q575 35 904 33 T1690 120', 'M1690 65 Q1480 229 1110 214 T540 330'),
        ('M585 -100 Q485 215 954 209 T1690 84', 'M1690 185 Q1470 10 1010 30 T606 -100'),
        ('M530 330 C650 -95 1100 132 1310 29 S1550 180 1700 150', 'M1700 30 C1450 250 1290 192 952 216 S610 197 530 330'),
        ('M580 -100 C540 195 710 208 1010 216 S1480 34 1700 170', 'M1700 210 Q1490 14 1070 34 T540 -100'),
        ('M570 330 C550 54 820 22 1070 29 S1430 222 1700 95', 'M1700 130 C1420 240 1100 209 880 205 S620 110 570 330'),
    ]
    assert len(routes) == len(TRACKS)
    frames = ''.join(
        f'{100*i/len(routes):g}%{{offset-path:path("{out} {back}")}}'
        for i,(out,back) in enumerate(routes)
    )
    trail = ''.join(
        f'<circle class="wake" r="{5-i*.25}" opacity="{.55-i*.03:.2f}" style="animation-delay:{-.62+i*.026}s"/>'
        for i in range(1,16)
    )
    return f'''<style>
.jet{{transform:translate(650px,120px) rotate(55deg)}}
.wake{{display:none}}
@media(prefers-reduced-motion:no-preference){{
@supports (offset-path:path("M0 0 L1 1")){{
.jet,.wake{{transform:none;offset-anchor:0px 0px;offset-rotate:auto 90deg;
animation:route {8*len(routes)}s step-end infinite,cruise 8s linear infinite;animation-delay:-.62s}}
.wake{{display:inline;fill:#d89565}}
@keyframes route{{{frames}100%{{offset-path:path("{' '.join(routes[0])}")}}}}
@keyframes cruise{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
}}
}}</style>
{trail}
<g class="jet">{emblem('ox-emblem.png',-77,-77,154)}</g>'''


# Additional titles from the Belarus daily chart, 2026-06-19.
TRACKS = [
    ('ДИНАСТИЯ', 'VILLIAN, madk1d'),
    ('17 ножевых', ''),
    ('8 миля', 'madk1d, VILLIAN'),
    ('Jealous', '9mice feat. madk1d +2'),
    ('Шадэ', 'By Индия, Xcho, МОТ'),
]


def player(fc):
    grooves = ''.join(f'<circle r="{r}" fill="none" stroke="#9faeae" stroke-opacity="{.19 if r%21 else .38}" stroke-width="1"/>' for r in range(72,187,3))
    labels = []
    for i,(title,artist) in enumerate(TRACKS):
        labels.append(f'''<g class="track" opacity="0" style="animation-delay:{(i-len(TRACKS))*8}s">
<text x="38" y="{114 if artist else 144}" font-size="{min(72,720//len(title))}">{escape(title)}</text>
<text x="40" y="170" style="font-size:{min(40,760//max(1,len(artist)))}px;font-weight:400;letter-spacing:0">{escape(artist)}</text>
</g>''')
    return f'''<defs>
<linearGradient id="glint" x1="0" y1="0" x2="1" y2=".3">
<stop stop-color="#fff" stop-opacity="0"/><stop offset=".48" stop-color="#d8efe8" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<linearGradient id="steel"><stop stop-color="#68716d"/><stop offset=".45" stop-color="#f8e9ca"/><stop offset="1" stop-color="#847b69"/></linearGradient>
<radialGradient id="disc"><stop stop-color="#293538"/><stop offset="1" stop-color="#090e12"/></radialGradient>
</defs>
<style>
@media(prefers-reduced-motion:no-preference){{
.brand{{animation:caption 8s infinite}}
@keyframes caption{{0%,35%,100%{{opacity:1}}42%,93%{{opacity:0}}}}
.track{{animation:album {len(TRACKS)*8}s infinite}}
@keyframes album{{0%,8%,19%,100%{{opacity:0}}9%,18%{{opacity:1}}}}
.needle{{animation:cue 8s ease-in-out infinite;transform-origin:790px 0}}
@keyframes cue{{0%,100%{{transform:rotate(-9deg)}}20%,85%{{transform:rotate(5deg)}}}}
}}</style>
<g transform="translate(633 120)">
<circle r="193" fill="url(#disc)" stroke="#090e12" stroke-width="6"/>
{grooves}
<g class="record">
<path fill="url(#glint)" d="M-94 -160 A186 186 0 0 1 61 -176 L0 0Z M94 160 A186 186 0 0 1 -61 176 L0 0Z"/>
<circle r="68" fill="#839778"/><circle r="61" fill="#15180f"/>
<circle cy="-53" r="4" fill="#ddd7b8"/>
</g></g>
{emblem('caolis.svg',585,72,96)}
<g class="needle">
<path d="M790 -18 L771 87 Q770 96 761 106 L735 134" stroke="#090e12" stroke-width="18" fill="none"/>
<path d="M790 -18 L771 87 Q770 96 761 106 L735 134" stroke="url(#steel)" stroke-width="10" fill="none"/>
<g transform="translate(734 134) rotate(43)"><rect x="-12" y="-17" width="24" height="46" rx="4" fill="#565650"/><rect x="-10" y="14" width="20" height="15" fill="#d2af78"/></g>
</g>
<g fill="{fc}"><text class="brand" x="38" y="150" font-size="89">Caolis</text>{''.join(labels)}</g>'''


def snowfall():
    flakes = ''.join(
        f'<circle cx="{18 + i*137 % 756}" cy="-5" r="{1.6 + i%3*.45:.2f}" '
        f'style="animation-duration:{12-i%3*2}s;animation-delay:-{(i*7%17+.5)/17*(12-i%3*2):.2f}s"/>'
        for i in range(17)
    )
    return f'''<style>
@media(prefers-reduced-motion:no-preference){{
.snow circle{{animation:fall linear infinite}}
@keyframes fall{{
  0%{{transform:translate(0,0)}}
  35%{{transform:translate(12px,89px)}}
  70%{{transform:translate(4px,178px)}}
  100%{{transform:translate(17px,255px)}}
}}
}}
</style>
<g class="snow" fill="white" opacity=".76">{flakes}</g>'''


def draw(dark):
    sky, horizon, sun, ink = (('#1e2449','#fc7551','#ffdc91','#fff3dc') if dark
                               else ('#ffe6b4','#ffa363','#ff622d','#252340'))
    starscape = ''.join(f'<circle cx="{i*137%800}" cy="{i*i*17%155}" r="{.6+i%3*.35}" fill="white" opacity=".6"/>'
                        for i in range(1,55)) if dark else ''
    waves = ''.join(f'<path class="wave" style="animation-delay:-{i/5}s" d="M-5 {193+i*3} C180 {144+i*6} 290 {286-i*3} 470 {175+i*3} S670 {190-i*6} 810 {126+i*5}" fill="none" stroke="#ffd394" stroke-width="1.3"/>'
                    for i in range(16))
    save('intro',245,f'''
<style>@keyframes fly{{0%,100%{{transform:translate(-3px,4px) rotate(2deg)}}50%{{transform:translate(4px,-6px) rotate(-3deg)}}}}</style>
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
{snowfall()}
{plane(571,43,.94)}
<text x="35" y="123" font-size="82" fill="{ink}">nanodevmc</text>''')
    left, right = ('#33262a','#253532') if dark else ('#ffe1cc','#d8dfce')
    ox, caolis = ('#e7c9b8','#dce1ce') if dark else ('#242543','#242543')
    panorama = f'''
<rect width="800" height="240" fill="{left}"/>
<rect x="800" width="800" height="240" fill="{right}"/>
<circle cx="650" cy="120" r="104" fill="#743d34" opacity=".32"/>
<path d="M800 24V216" stroke="{ox}" stroke-opacity=".4" stroke-width="2" stroke-linecap="round"/>
<text x="38" y="150" font-size="89" fill="{ox}">oxDesktop</text>
<g transform="translate(800 0)">{player(caolis)}</g>
{airshow()}'''
    save('projects-left', 240, panorama)
    save('projects-right', 240, panorama, x=800)
    colors = ['#303340' if dark else '#eeeae6','#ffcc99','#ff995e','#f56621','#c33c00']
    grid = ''.join(f'<rect x="{i//7*15+4}" y="{i%7*15}" width="12" height="12" rx="3" fill="{colors[int(level)]}"/>'
                   for i,(_,level) in enumerate(days[-364:]))
    save('activity',105,grid)


def picture(name,alt,width=100):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{OUT}/{name}-dark.svg"><img src="{OUT}/{name}-light.svg" width="{width}%" alt="{alt}"></picture>'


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

<a href="{BASE}/oxDesktop">{picture('projects-left','oxDesktop',50)}</a><a href="{BASE}/Caolis">{picture('projects-right','Caolis',50)}</a>

**[oxDesktop]({BASE}/oxDesktop)** brings custom themes and privacy controls to Telegram on Windows and Linux. [See the interface](assets/nano/chat.png) or [join the community](https://t.me/oxDesktop).

**[Caolis]({BASE}/Caolis)** mixes local music with online discoveries on Windows and Android. Your listening history stays on your device. No account required.

<details>
<summary>Tools and other projects</summary>

**Languages**　C++, Go, Kotlin, TypeScript, Python. Currently learning Go.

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
