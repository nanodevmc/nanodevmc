"""Check rendered profile assets before publication."""
import re
from pathlib import Path
from xml.etree import ElementTree

readme = Path('README.md').read_text()
sources = re.findall(r'(?:srcset|src)="([^"]+)"', readme)
assert set(sources) == {f'assets/nano/{name}-{mode}.svg'
                        for name in ('intro', 'projects-left', 'projects-right', 'activity')
                        for mode in ('light', 'dark')}
for file in sources:
    root = ElementTree.parse(file).getroot()
    assert root.tag == '{http://www.w3.org/2000/svg}svg'
    assert file.replace('-light.', '-dark.') in sources
    assert file.replace('-dark.', '-light.') in sources
    if 'projects-' in file:
        x = 800 if 'projects-right' in file else 0
        assert root.get('viewBox') == f'{x} 0 800 240'
        assert len(root.findall('.//{*}image')) == 2
    for img in root.findall('.//{*}image'):
        assert img.attrib['href'].startswith('data:image/')
assert 'Nattive-Goland' in readme
for project in ('oxDesktop', 'Caolis'):
    assert f'https://github.com/nanodevmc/{project}' in readme

for mode in ('light', 'dark'):
    left = Path(f'assets/nano/projects-left-{mode}.svg').read_text()
    right = Path(f'assets/nano/projects-right-{mode}.svg').read_text()
    assert left.partition('>')[2] == right.partition('>')[2]
links = re.findall(r'<a href="([^"]+)"><picture>.*?projects-(left|right)-light.svg" width="50%"', readme)
assert links == [('https://github.com/nanodevmc/oxDesktop', 'left'),
                 ('https://github.com/nanodevmc/Caolis', 'right')]
assert '</picture></a><a href="https://github.com/nanodevmc/Caolis">' in readme
