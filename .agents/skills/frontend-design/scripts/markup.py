"""Lettura dei tag HTML/JSX condivisa dai due audit di frontend-design.

Le regex del tipo <tag[^>]*> si fermano alla prima freccia di onChange={e => ...}:
qui le parentesi graffe e le virgolette si saltano intere.
"""
import os
import re
from pathlib import Path
from typing import NamedTuple

SKIP_DIRS = {'node_modules', '.git', 'dist', 'build', 'out', 'coverage', '.next', '.nuxt', '.svelte-kit',
             '.venv', 'venv', '.agent', '.agents', '.agents.backups', '.scroll-studio'}


class Tag(NamedTuple):
    name: str
    attrs: str
    start: int
    end: int
    self_closing: bool


def find_files(root: Path, extensions: set) -> list:
    """File del progetto con una delle estensioni, senza dipendenze e cartelle di build."""
    if root.is_file():
        return [root] if root.suffix.lower() in extensions else []
    found = []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        found += [Path(folder) / name for name in sorted(names) if Path(name).suffix.lower() in extensions]
    return found


def strip_comments(content: str) -> str:
    """Toglie i commenti HTML e JSX senza spostare le posizioni."""
    return re.sub(r'<!--.*?-->|\{/\*.*?\*/\}', lambda m: ' ' * len(m.group()), content, flags=re.S)


def tags(content: str, *names: str):
    """Restituisce i tag di apertura richiesti (nomi HTML in minuscolo, come nel JSX)."""
    for match in re.finditer(r'<(' + '|'.join(names) + r')(?=[\s/>])', content):
        depth, quote, index = 0, None, match.end()
        while index < len(content):
            char = content[index]
            if quote:
                if char == quote:
                    quote = None
            elif char in '"\'`':
                quote = char
            elif char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
            elif char == '>' and depth <= 0:
                break
            index += 1
        attrs = content[match.end():index]
        yield Tag(match.group(1), attrs, match.start(), index + 1, attrs.rstrip().endswith('/'))


def has(attrs: str, *names: str) -> bool:
    """Vero se il tag ha uno degli attributi, anche nella forma :attr o v-bind:attr di Vue."""
    return any(re.search(r'(?<![\w-])' + re.escape(name) + r'(?=[\s=/]|$)', attrs, re.I) for name in names)


def spreads(attrs: str) -> bool:
    """Vero se gli attributi arrivano anche da uno spread: quello che manca può essere lì."""
    return '{...' in attrs.replace(' ', '') or 'v-bind="' in attrs


def inside(content: str, position: int, tag: str) -> bool:
    """Vero se la posizione cade dentro un elemento <tag>...</tag>."""
    before = content[:position]
    return len(re.findall(rf'<{tag}(?=[\s>])', before)) > before.count(f'</{tag}>')


def line_of(content: str, position: int) -> int:
    return content.count('\n', 0, position) + 1
