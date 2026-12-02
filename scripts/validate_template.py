"""Check local Unraid template contracts; no Unraid runtime required."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1]
template = root / 'unraid-templates/nordpol-chaos.xml'
xml = ET.parse(template).getroot()
assert xml.tag == 'Container' and xml.attrib['version'] == '2'
assert xml.findtext('Name') == 'nordpol-chaos'
assert xml.findtext('Network') == 'bridge'
assert xml.findtext('Privileged') == 'false'
image = xml.findtext('Repository')
assert re.fullmatch(r'ghcr\.io/[a-z0-9._-]+/[a-z0-9._-]+:latest', image)
assert image in (root / 'compose.ghcr.yaml').read_text()
assert xml.findtext('WebUI') == 'http://[IP]:[PORT:8080]/'
configs = {c.attrib['Target']: c for c in xml.findall('Config')}
assert set(configs) == {'8080', 'MAX_ROOMS', 'VOICE_MAX_TALKERS'}
assert configs['8080'].attrib['Type'] == 'Port'
assert configs['8080'].attrib['Mode'] == 'tcp'
assert configs['MAX_ROOMS'].attrib['Type'] == 'Variable'
assert int(configs['MAX_ROOMS'].attrib['Default']) >= 1
assert 1<=int(configs['VOICE_MAX_TALKERS'].attrib['Default'])<=16
for key in ('Icon', 'ReadMe', 'Screenshot', 'TemplateURL'):
    url = xml.findtext(key)
    rel = url.split('/main/', 1)[1]
    assert (root / rel).is_file(), (key, rel)
assert 'EXPOSE 8080' in (root / 'Dockerfile').read_text()
assert re.fullmatch(r'\d+\.\d+\.\d+(?:-[a-zA-Z0-9.]+)?\n?', (root / 'VERSION').read_text())
print('Unraid template and package references: PASS')
