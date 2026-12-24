#!/usr/bin/env python3
"""
Accessibility Checker - audit statico di accessibilità su HTML/JSX/TSX/Vue/Svelte

Uso:
    python accessibility_checker.py <cartella_progetto | file>

ERRORI (fanno fallire il controllo): problemi certi, leggibili dal codice.
    - immagini senza attributo alt
    - pagina HTML senza lang
    - campi di un form senza alcun nome accessibile
    - pulsanti vuoti
    - role="button" non raggiungibile da tastiera
    - zoom disattivato nel viewport

AVVISI (non fanno fallire): da valutare nel contesto.
    - onClick su elementi non interattivi, tabindex positivo, autoplay con audio, campo con il solo placeholder

Un esito positivo non certifica la conformità WCAG: contrasto, ordine del focus
e lettura con uno screen reader si provano nel browser.
"""

import json
import re
import sys
from pathlib import Path

from markup import find_files, has, inside, line_of, spreads, strip_comments, tags

EXTENSIONS = {'.html', '.jsx', '.tsx', '.vue', '.svelte'}
NAMES = ('aria-label', 'aria-labelledby', 'title')
NOT_FIELDS = re.compile(r'type=["\'{]*(hidden|submit|button|reset|image)', re.I)


def check_file(path: Path) -> tuple:
    """Restituisce (errori, avvisi) come liste di (riga, messaggio)."""
    content = strip_comments(path.read_text(encoding='utf-8', errors='replace'))
    errors, warnings = [], []

    def add(target, position, message):
        target.append((line_of(content, position), message))

    for tag in tags(content, 'img'):
        if not has(tag.attrs, 'alt') and not spreads(tag.attrs):
            add(errors, tag.start, 'Immagine senza alt (alt="" se è decorativa)')

    for tag in tags(content, 'html'):
        if not has(tag.attrs, 'lang') and not spreads(tag.attrs):
            add(errors, tag.start, "Manca l'attributo lang su <html>")

    for tag in tags(content, 'meta'):
        if 'viewport' in tag.attrs and re.search(r'user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0*)?\b', tag.attrs):
            add(errors, tag.start, 'Il viewport disattiva lo zoom')

    for tag in tags(content, 'input', 'select', 'textarea'):
        if NOT_FIELDS.search(tag.attrs) or spreads(tag.attrs) or has(tag.attrs, *NAMES):
            continue
        # Con un id la label può stare in un altro componente: non si può dire che manchi
        if has(tag.attrs, 'id') or inside(content, tag.start, 'label'):
            continue
        if has(tag.attrs, 'placeholder'):
            add(warnings, tag.start, f'<{tag.name}> con il solo placeholder: aggiungi una label')
        else:
            add(errors, tag.start, f'<{tag.name}> senza label né aria-label')

    for tag in tags(content, 'button'):
        if has(tag.attrs, *NAMES) or spreads(tag.attrs) or re.search(r'dangerouslySetInnerHTML|v-html|v-text|children=', tag.attrs):
            continue
        close = content.find('</button>', tag.end)
        if tag.self_closing or (close >= 0 and not content[tag.end:close].strip()):
            add(errors, tag.start, 'Pulsante vuoto, senza testo accessibile')

    for tag in tags(content, 'div', 'span', 'li', 'p', 'section', 'article', 'td', 'tr', 'img'):
        if spreads(tag.attrs):
            continue
        is_button = re.search(r'role=["\'{]+button', tag.attrs)
        focusable = has(tag.attrs, 'tabindex')
        if is_button and not focusable:
            add(errors, tag.start, 'role="button" senza tabIndex: la tastiera non lo raggiunge (meglio <button>)')
        elif has(tag.attrs, 'onclick', '@click', 'on:click') and not has(tag.attrs, 'onkeydown', 'onkeyup', '@keydown', '@keyup', 'on:keydown'):
            add(warnings, tag.start, f'onClick su <{tag.name}> senza tastiera: usa <button> se è un comando')

    for match in re.finditer(r'tabindex=["\'{]+([1-9]\d*)', content, re.I):
        add(warnings, match.start(), f"tabIndex positivo ({match.group(1)}): altera l'ordine del focus")

    for tag in tags(content, 'video', 'audio'):
        if has(tag.attrs, 'autoplay') and not has(tag.attrs, 'muted'):
            add(warnings, tag.start, f'<{tag.name}> in autoplay con audio')

    return sorted(errors), sorted(warnings)


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        pass
    project = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
    if not project.exists():
        print(json.dumps({'status': 'failed', 'message': 'Percorso inesistente'}))
        return 1
    root = project if project.is_dir() else project.parent
    files = find_files(project, EXTENSIONS)
    totals = {'ERRORE': 0, 'AVVISO': 0}
    for path in files:
        for label, items in zip(totals, check_file(path)):
            totals[label] += len(items)
            for line, message in items:
                print(f'[{label}] {path.relative_to(root).as_posix()}:{line} {message}')
    status = 'not_applicable' if not files else 'failed' if totals['ERRORE'] else 'passed'
    message = 'Nessun file UI trovato' if not files else (
        f"{len(files)} file, {totals['ERRORE']} errori, {totals['AVVISO']} avvisi; non certifica la conformità WCAG")
    print(json.dumps({'script': 'accessibility_checker', 'status': status, 'files_checked': len(files),
                      'errors': totals['ERRORE'], 'warnings': totals['AVVISO'], 'message': message},
                     indent=2, ensure_ascii=False))
    return 1 if status == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
