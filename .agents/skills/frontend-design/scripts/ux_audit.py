#!/usr/bin/env python3
"""
Audit UX - controlli statici su HTML, JSX/TSX, Vue, Svelte e CSS

Uso:
    python ux_audit.py <cartella_progetto | file> [--json]

PROBLEMI (fanno fallire l'audit): solo difetti certi per chi usa la pagina.
    - immagini senza attributo alt
    - focus nascosto senza un'alternativa visibile in tutto il progetto

AVVISI (non fanno fallire): da valutare rispetto a brand, contenuto e richiesta.
    - movimento: nessun prefers-reduced-motion, animazione di proprietà di layout, GSAP senza cleanup
    - struttura: livelli di titolo saltati, più di 7 voci in una <nav>, testo sotto i 12px
    - stile: più di 3 famiglie di font, viola/indaco (scelta di ripiego frequente nelle UI generate)

Lo stile non fa mai fallire l'audit: le preferenze di design sono in frontend-design/SKILL.md
e il brand dell'utente viene prima.
"""

import json
import re
import sys
from pathlib import Path

from markup import find_files, has, line_of, spreads, strip_comments, tags

EXTENSIONS = {'.html', '.jsx', '.tsx', '.vue', '.svelte', '.css', '.scss'}
SCRIPTS = {'.js', '.ts', '.mjs'}   # solo per sapere se il progetto gestisce focus e reduced motion
LAYOUT = r'(?:width|height|top|left|right|bottom|margin|padding)'
GENERIC_FONTS = {'sans-serif', 'serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-sans-serif',
                 'ui-serif', 'ui-monospace', 'inherit', 'initial', 'unset', '-apple-system'}
PURPLE = re.compile(r'\b(?:bg|text|from|via|to|border|ring|fill)-(?:purple|violet|indigo|fuchsia)-\d+'
                    r'|#(?:8b5cf6|a855f7|9333ea|7c3aed|6d28d9|a78bfa|6366f1|4f46e5)\b', re.I)
MOTION = re.compile(r'@keyframes|\btransition\s*:|\banimate-(?!none)|\bgsap\b|framer-motion|motion/react')
REDUCED = re.compile(r'prefers-reduced-motion|useReducedMotion|motion-reduce:|motion-safe:|reducedMotion')
FOCUS = re.compile(r':focus|\bfocus(?:-visible|-within)?:')
NO_OUTLINE = re.compile(r'outline\s*:\s*(?:none|0)\b|\boutline-(?:none|hidden)\b')


def audit(files: list, root: Path) -> tuple:
    issues, warnings = [], []
    fonts, first = set(), {}
    motion = reduced = focus = False

    for path in files:
        content = strip_comments(path.read_text(encoding='utf-8', errors='replace'))
        content = re.sub(r'/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group()), content, flags=re.S)
        name = path.relative_to(root).as_posix()

        motion = motion or bool(MOTION.search(content))
        reduced = reduced or bool(REDUCED.search(content))
        focus = focus or bool(FOCUS.search(content))
        if path.suffix.lower() in SCRIPTS:
            continue

        def warn(position, message):
            warnings.append(f'{name}:{line_of(content, position)} {message}')

        for tag in tags(content, 'img'):
            if not has(tag.attrs, 'alt') and not spreads(tag.attrs):
                issues.append(f'{name}:{line_of(content, tag.start)} Immagine senza alt (alt="" se è decorativa)')

        outline = NO_OUTLINE.search(content)
        if outline:
            first.setdefault('outline', f'{name}:{line_of(content, outline.start())}')

        # Movimento
        for block in re.finditer(r'@keyframes[^{]*\{((?:[^{}]*\{[^{}]*\})*)', content):
            prop = re.search(rf'[{{;\s]({LAYOUT})\s*:', block.group(1))
            if prop:
                warn(block.start(), f"@keyframes anima '{prop.group(1)}': meglio transform e opacity")
        for match in re.finditer(rf'\btransition\s*:[^;}}]*?\b({LAYOUT}|all)\b', content):
            warn(match.start(), f"transition su '{match.group(1)}': elenca solo le proprietà che servono, meglio transform e opacity")
        if re.search(r'\bgsap\.(?:to|from|fromTo|timeline)\(', content) and re.search(r'\buseEffect|\bonMounted|\bonMount\b', content) \
                and not re.search(r'useGSAP|gsap\.context|gsap\.matchMedia|\.kill\(|\.revert\(', content):
            warn(content.index('gsap.'), 'GSAP in un componente senza cleanup: usa useGSAP() o gsap.context().revert()')

        # Struttura
        levels = [(int(tag.name[1]), tag.start) for tag in tags(content, 'h1', 'h2', 'h3', 'h4', 'h5', 'h6')]
        for (current, _), (following, position) in zip(levels, levels[1:]):
            if following > current + 1:
                warn(position, f'Livello di titolo saltato (h{current} → h{following})')
        for tag in tags(content, 'nav'):
            body = content[tag.end:content.find('</nav>', tag.end)]
            links = len(re.findall(r'<(?:a|Link|NavLink|NuxtLink|RouterLink)[\s>]', body))
            if links > 7:
                warn(tag.start, f'{links} voci nella navigazione: valuta un raggruppamento')
        for match in re.finditer(r'font-size\s*:\s*(\d+(?:\.\d+)?)px|\btext-\[(\d+(?:\.\d+)?)px\]', content):
            if float(match.group(1) or match.group(2)) < 12:
                warn(match.start(), f'Testo da {match.group(1) or match.group(2)}px: sotto i 12px si legge male')

        # Stile
        for match in re.finditer(r'font-family\s*:\s*([^;}\n]+)', content):
            font = match.group(1).split(',')[0].strip().strip('"\'').lower()
            if font and font not in GENERIC_FONTS and not font.startswith(('var(', '$', '{')):
                fonts.add(font)
        purple = PURPLE.search(content)
        if purple:
            first.setdefault('purple', f'{name}:{line_of(content, purple.start())}')

    if 'outline' in first and not focus:
        issues.append(f"{first['outline']} outline tolto e nessuno stile :focus nel progetto: chi usa la tastiera non vede il focus")
    if motion and not reduced:
        warnings.append('Il progetto ha animazioni ma non gestisce prefers-reduced-motion')
    if len(fonts) > 3:
        warnings.append(f"{len(fonts)} famiglie di font ({', '.join(sorted(fonts))}): di solito ne bastano 2 o 3")
    if 'purple' in first:
        warnings.append(f"{first['purple']} viola/indaco: va bene se lo chiede il brand o l'utente, non come ripiego")
    return issues, warnings


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        pass
    args = [arg for arg in sys.argv[1:] if arg != '--json']
    if len(args) != 1:
        print('Uso: python ux_audit.py <cartella_progetto | file> [--json]')
        return 1
    target = Path(args[0]).resolve()
    if not target.exists():
        print(json.dumps({'status': 'failed', 'message': 'Percorso inesistente'}))
        return 1
    ui_files = find_files(target, EXTENSIONS)
    files = ui_files + (find_files(target, SCRIPTS) if ui_files and target.is_dir() else [])
    issues, warnings = audit(files, target if target.is_dir() else target.parent)
    status = 'not_applicable' if not ui_files else 'failed' if issues else 'passed'
    report = {'script': 'ux_audit', 'status': status, 'files_checked': len(ui_files),
              'issues': issues, 'warnings': warnings,
              'message': f'{len(issues)} problemi, {len(warnings)} avvisi da valutare nel contesto' if ui_files else 'Nessun file UI trovato'}
    if '--json' not in sys.argv:
        for item in issues:
            print(f'[PROBLEMA] {item}')
        for item in warnings:
            print(f'[AVVISO] {item}')
    print(json.dumps(report, ensure_ascii=False, indent=None if '--json' in sys.argv else 2))
    return 1 if issues else 0


if __name__ == '__main__':
    sys.exit(main())
