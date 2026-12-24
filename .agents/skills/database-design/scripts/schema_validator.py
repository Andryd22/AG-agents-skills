#!/usr/bin/env python3
"""
Schema Validator - controllo statico degli schema Prisma

Uso:
    python schema_validator.py <cartella_progetto>

Controlla nomi dei model, chiave primaria o univoca e indici sulle foreign key
(anche composti: conta la prima colonna). Le segnalazioni sono avvisi.
Gli schema Drizzle vengono trovati ma non analizzati.
"""

import json
import os
import re
import sys
from pathlib import Path

SKIP = {'node_modules', '.git', 'dist', 'build', '.next', '.venv', 'venv', '.agent', '.agents', '.agents.backups'}


def find_schemas(root: Path) -> tuple:
    """Restituisce (file Prisma, file Drizzle)."""
    prisma, drizzle = [], []
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            path = Path(folder) / name
            if name.endswith('.prisma'):
                prisma.append(path)
            elif name.endswith('.ts') and ('schema' in path.stem.lower() or path.parent.name == 'schema'):
                if re.search(r'from\s+["\']drizzle-orm', path.read_text(encoding='utf-8', errors='replace')):
                    drizzle.append(path)
    return prisma, drizzle


def first_columns(body: str) -> set:
    """Colonne già coperte da un indice: singole (@id, @unique) o prime di un indice composto."""
    covered = set(re.findall(r'^\s*(\w+)\s+[^\n]*@(?:id|unique)\b', body, re.M))
    for columns in re.findall(r'@@(?:index|unique|id)\(\s*(?:fields:\s*)?\[\s*(\w+)', body):
        covered.add(columns)
    return covered


def check_schema(content: str) -> list:
    content = re.sub(r'//[^\n]*', '', content)
    warnings = []
    # MySQL crea da solo gli indici delle foreign key, tranne con relationMode = "prisma"
    auto_index = bool(re.search(r'provider\s*=\s*"mysql"', content)) and 'relationMode' not in content
    for name, body in re.findall(r'^\s*model\s+(\w+)\s*\{(.*?)^\s*\}', content, re.M | re.S):
        if not name[0].isupper():
            warnings.append(f"Il model '{name}' dovrebbe essere in PascalCase")
        if not re.search(r'@@?(?:id|unique)\b', body):
            warnings.append(f"Il model '{name}' non ha @id, @@id né un campo univoco: Prisma lo rifiuta")
        covered = first_columns(body)
        for fields in re.findall(r'@relation\([^)]*?fields:\s*\[([^\]]+)\]', body):
            column = fields.split(',')[0].strip()
            if column not in covered and not auto_index:
                warnings.append(f"{name}.{column} è una foreign key senza indice: valuta @@index([{fields.strip()}])")
    for name in re.findall(r'^\s*enum\s+(\w+)\s*\{', content, re.M):
        if not name[0].isupper():
            warnings.append(f"L'enum '{name}' dovrebbe essere in PascalCase")
    return warnings


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except AttributeError:
        pass
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
    if not root.is_dir():
        print(json.dumps({'status': 'failed', 'message': 'Cartella inesistente'}))
        return 1
    prisma, drizzle = find_schemas(root)
    # Prisma permette di dividere lo schema in più file: si leggono insieme
    warnings = check_schema('\n'.join(p.read_text(encoding='utf-8', errors='replace') for p in prisma)) if prisma else []
    for item in warnings:
        print(f'[AVVISO] {item}')
    if drizzle:
        status, message = 'skipped', 'Schema Drizzle rilevato ma non validato'
    elif prisma:
        status, message = 'passed', f'{len(prisma)} file Prisma, {len(warnings)} avvisi'
    else:
        status, message = 'not_applicable', 'Nessuno schema trovato'
    print(json.dumps({'script': 'schema_validator', 'status': status, 'message': message,
                      'schemas_checked': len(prisma), 'warnings': warnings}, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
