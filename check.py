"""Checks that mac/ and windows/ hold the same skills. Only the files in ADJUSTED may differ, each for the reason that stands there."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
ADJUSTED = {
    'motion-deck/SKILL.md': 'a syntax check without awk, and what to do without an Artifact tool',
    'white-paper/SKILL.md': 'how to name another Chrome, and the fonts that Windows has',
    'white-paper/scripts/render.py': 'finds Chrome on Windows, and reads and writes UTF-8',
}


def files(system):
    """Path below the system's folder -> contents, with the same line ends everywhere."""
    folder = ROOT / system
    return {p.relative_to(folder).as_posix(): p.read_bytes().replace(b'\r\n', b'\n') for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


mac, windows = files('mac'), files('windows')
wrong = [f'only in mac/: {name}' for name in sorted(mac.keys() - windows.keys())]
wrong += [f'only in windows/: {name}' for name in sorted(windows.keys() - mac.keys())]
for name in sorted(mac.keys() & windows.keys()):
    if mac[name] != windows[name] and name not in ADJUSTED:
        wrong.append(f'differs, but is not in ADJUSTED: {name}')
    if mac[name] == windows[name] and name in ADJUSTED:
        wrong.append(f'is in ADJUSTED, but does not differ: {name}')
wrong += [f'is in ADJUSTED, but does not exist: {name}' for name in sorted(ADJUSTED.keys() - mac.keys())]
wrong += [f'has no SKILL.md: {skill}' for skill in sorted({name.split('/')[0] for name in mac}) if f'{skill}/SKILL.md' not in mac]
print('\n'.join(wrong) or f'{len(mac)} files in both folders, {len(ADJUSTED)} of them adjusted for Windows.')
sys.exit(1 if wrong else 0)
