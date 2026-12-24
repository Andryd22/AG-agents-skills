#!/usr/bin/env python3
"""
Session Manager - fotografia del progetto per /status

Uso:
    python .agents/scripts/session_manager.py status [cartella]
    python .agents/scripts/session_manager.py info [cartella]     # gli stessi dati in JSON

Legge solo quello che si può verificare: file di configurazione, cartelle, git e piani in docs/.
Non sa cosa stanno facendo gli agenti.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKIP = {'.git', 'node_modules', '.next', 'dist', 'build', '.venv', 'venv', '__pycache__', '.agent', '.agents',
        '.agents.backups', '.gemini'}
NODE_STACK = [
    (('next',), 'Next.js'), (('react',), 'React'), (('vue',), 'Vue'), (('nuxt',), 'Nuxt'), (('svelte',), 'Svelte'),
    (('astro',), 'Astro'), (('express',), 'Express'), (('fastify',), 'Fastify'), (('hono',), 'Hono'),
    (('@nestjs/core',), 'NestJS'), (('three',), 'Three.js'), (('gsap',), 'GSAP'), (('tailwindcss',), 'Tailwind CSS'),
    (('prisma', '@prisma/client'), 'Prisma'), (('drizzle-orm',), 'Drizzle'), (('typescript',), 'TypeScript'),
]
PYTHON_STACK = [('fastapi', 'FastAPI'), ('django', 'Django'), ('flask', 'Flask'), ('scikit-learn', 'scikit-learn'),
                ('pandas', 'pandas'), ('torch', 'PyTorch'), ('tensorflow', 'TensorFlow'), ('scrapling', 'Scrapling')]


def read(path: Path) -> str:
    try:
        return path.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ''


def node_info(root: Path) -> dict:
    if not (root / 'package.json').is_file():
        return {}
    try:
        data = json.loads(read(root / 'package.json'))
    except ValueError as error:
        return {'error': f'package.json non leggibile: {error}'}
    deps = {**(data.get('dependencies') or {}), **(data.get('devDependencies') or {})}
    return {'name': data.get('name'), 'version': data.get('version'),
            'stack': ['Node.js'] + [label for names, label in NODE_STACK if any(name in deps for name in names)]}


def python_stack(root: Path, extensions: dict) -> list:
    declared = read(root / 'requirements.txt') + read(root / 'pyproject.toml')
    if not declared and not extensions.get('.py') and not extensions.get('.ipynb'):
        return []
    found = [label for name, label in PYTHON_STACK if re.search(rf'(?<![\w-]){re.escape(name)}(?![\w-])', declared, re.I)]
    return ['Python'] + (['Jupyter'] if extensions.get('.ipynb') else []) + found


def latex_documents(root: Path) -> list:
    candidates = [root / 'main.tex', root / 'latex' / 'main.tex', *sorted((root / 'latex').glob('*/main.tex'))]
    return [path.parent.relative_to(root).as_posix() for path in candidates if path.is_file()]


def git_info(root: Path) -> dict:
    if not shutil.which('git'):
        return {}

    def run(*args):
        result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True,
                                encoding='utf-8', errors='replace', timeout=20)
        return result.stdout.rstrip('\n') if result.returncode == 0 else None

    status = run('status', '--porcelain')
    if status is None:
        return {}
    codes = [line[:2] for line in status.splitlines()]
    return {'branch': run('branch', '--show-current') or '(nessuno)',
            'new': sum(code == '??' or 'A' in code for code in codes),
            'modified': sum(code != '??' and 'A' not in code and 'D' not in code for code in codes),
            'deleted': sum('D' in code for code in codes),
            'last_commit': run('log', '-1', '--format=%h %s') or None}


def plans(root: Path) -> list:
    """Piani di /kit-plan con le caselle fatte e da fare."""
    result = []
    for path in sorted((root / 'docs').glob('PLAN-*.md')):
        text = read(path)
        result.append({'file': path.relative_to(root).as_posix(),
                       'done': len(re.findall(r'^\s*[-*] \[[xX]\]', text, re.M)),
                       'open': re.findall(r'^\s*[-*] \[ \]\s*(.+)', text, re.M)})
    return result


def collect(root: Path) -> dict:
    extensions, total = {}, 0
    for _, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        total += len(files)
        for name in files:
            suffix = Path(name).suffix.lower()
            extensions[suffix] = extensions.get(suffix, 0) + 1
    node, latex = node_info(root), latex_documents(root)
    return {'name': node.get('name') or root.name, 'path': str(root), 'version': node.get('version'),
            'stack': node.get('stack', []) + python_stack(root, extensions) + (['LaTeX'] if latex else []),
            'latex': latex, 'files': total, 'git': git_info(root), 'plans': plans(root),
            **({'error': node['error']} if 'error' in node else {})}


def print_status(info: dict) -> None:
    print('=== Stato del progetto ===\n')
    print(f"📁 Progetto: {info['name']}" + (f" {info['version']}" if info['version'] else ''))
    print(f"📂 Percorso: {info['path']}")
    print(f"🔧 Stack: {', '.join(info['stack']) or 'non riconosciuto'}")
    if info['latex']:
        print(f"📘 Documenti LaTeX: {', '.join(info['latex'])}")
    print(f"📄 File: {info['files']}")
    if 'error' in info:
        print(f"⚠️ {info['error']}")
    git = info['git']
    if git:
        print(f"🌿 Git: ramo {git['branch']}, {git['new']} nuovi, {git['modified']} modificati, {git['deleted']} eliminati da salvare")
        if git['last_commit']:
            print(f"   Ultimo commit: {git['last_commit']}")
    else:
        print('🌿 Git: non è un repository')
    for plan in info['plans']:
        print(f"\n📋 {plan['file']}: {plan['done']} fatti, {len(plan['open'])} da fare")
        for task in plan['open'][:5]:
            print(f'   • {task}')


def main() -> int:
    # Una console Windows in cp1252 non sa scrivere le emoji
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    parser = argparse.ArgumentParser(description='Stato del progetto')
    parser.add_argument('command', choices=['status', 'info'], nargs='?', default='status')
    parser.add_argument('path', nargs='?', default='.', help='cartella del progetto')
    args = parser.parse_args()
    root = Path(args.path).resolve()
    if not root.is_dir():
        print(f'Cartella inesistente: {root}', file=sys.stderr)
        return 1
    info = collect(root)
    if args.command == 'info':
        print(json.dumps(info, indent=2, ensure_ascii=False))
    else:
        print_status(info)
    return 0


if __name__ == '__main__':
    sys.exit(main())
