"""Check rendered profile assets before publication."""
import re
from pathlib import Path
from xml.etree import ElementTree

readme = Path('README.md').read_text()
sources = re.findall(r'(?:srcset|src)="([^"]+)"', readme)
assert len(sources) == 8
for file in sources:
    root = ElementTree.parse(file).getroot()
    assert root.tag == '{http://www.w3.org/2000/svg}svg'
    assert file.replace('-light.', '-dark.') in sources
    assert file.replace('-dark.', '-light.') in sources
    for img in root.findall('.//{*}image'):
        assert img.attrib['href'].startswith('data:image/')
assert 'Nattive-Goland' in readme
for project in ('oxDesktop', 'Caolis'):
    assert f'https://github.com/nanodevmc/{project}' in readme
