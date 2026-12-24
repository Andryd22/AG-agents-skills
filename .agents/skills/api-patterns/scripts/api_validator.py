#!/usr/bin/env python3
"""
API Validator - controllo statico di endpoint e specifiche OpenAPI

Uso:
    python api_validator.py <cartella_progetto>

ERRORI (fanno fallire): specifica OpenAPI illeggibile, senza versione, senza endpoint
o con operazioni senza risposte dove la versione le richiede.
AVVISI (non fanno fallire): nel codice degli endpoint, corpo della richiesta usato senza
una validazione riconoscibile, autenticazione non riconoscibile sulle scritture, dettagli
dell'errore restituiti al client.

Conta solo i file che definiscono davvero un endpoint: client, costanti e tipi con "api"
nel nome non c'entrano. Gestione degli errori e autenticazione possono stare nel framework
o in un middleware, quindi la loro assenza in un file non è mai un errore.
"""
import json
import os
import re
import sys
from pathlib import Path

SKIP = {'node_modules', '.git', 'dist', 'build', '.next', '__pycache__', '.venv', 'venv',
        '.agent', '.agents', '.agents.backups'}
CODE = {'.ts', '.js', '.mjs', '.tsx', '.jsx', '.py'}
METHODS = ('get', 'post', 'put', 'patch', 'delete', 'head', 'options', 'trace')
ENDPOINT = re.compile(
    r'export\s+(?:async\s+)?(?:function|const)\s+(?:GET|POST|PUT|PATCH|DELETE)\b'          # Next.js route handler
    r'|\b(?:app|router|server|fastify|api|\w+Router|\w+Routes)\.(?:get|post|put|patch|delete)\(\s*["\'`]/'  # Express, Hono, Fastify
    r'|^\s*@\w+\.(?:get|post|put|patch|delete|route)\(\s*["\']'                            # FastAPI, Flask
    r'|^\s*@(?:Get|Post|Put|Patch|Delete)\('                                               # NestJS
    r'|export\s+default\s+(?:async\s+)?function\s+\w*\s*\(\s*req\b', re.M)                 # Next.js pages/api
WRITES = re.compile(r'\b(?:POST|PUT|PATCH|DELETE)\b|\.(?:post|put|patch|delete)\(|@(?:Post|Put|Patch|Delete)\(')
BODY = re.compile(r'\breq(?:uest)?\.(?:body|json\(\)|get_json\()|\bc\.req\.json\(')
VALIDATION = re.compile(r'validat|schema|\bzod\b|\bz\.|\bjoi\b|\byup\b|valibot|pydantic|BaseModel|safeParse|\.parse\(', re.I)
AUTH = re.compile(r'auth|jwt|session|token|guard|middleware|current_user|apikey|api_key|signature', re.I)
LEAK = re.compile(r'(?:json|send)\([^)]*\b(?:err|error|e)\.stack\b|traceback\.format_exc\(\)')


def project_files(root: Path):
    for folder, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for name in sorted(names):
            yield Path(folder) / name


def check_spec(path: Path) -> tuple:
    """Controlla una specifica OpenAPI o Swagger. Lo YAML si controlla solo nella struttura di base."""
    content = path.read_text(encoding='utf-8', errors='replace')
    if path.suffix != '.json':
        errors = [] if re.search(r'^\s*["\']?(?:openapi|swagger)["\']?\s*:', content, re.M) else ['Versione OpenAPI mancante']
        if not re.search(r'^\s*["\']?(?:paths|webhooks|components)["\']?\s*:', content, re.M):
            errors.append('Nessun endpoint definito')
        return errors, []
    try:
        spec = json.loads(content)
    except ValueError as error:
        return [f'JSON non valido: {error}'], []
    if not isinstance(spec, dict):
        return ['La specifica non è un oggetto JSON'], []
    errors, warnings = [], []
    version = str(spec.get('openapi') or spec.get('swagger') or '')
    if not version:
        errors.append('Versione OpenAPI mancante')
    if not any(key in spec for key in ('paths', 'webhooks', 'components')):
        errors.append('Nessun endpoint definito')
    needs_responses = version.startswith(('2.', '3.0'))   # dalla 3.1 responses è facoltativo
    for route, operations in (spec.get('paths') or {}).items():
        for method, details in (operations or {}).items():
            if method not in METHODS or not isinstance(details, dict):
                continue
            label = f'{method.upper()} {route}'
            if not details.get('responses'):
                (errors if needs_responses else warnings).append(f'{label}: nessuna risposta definita')
            if not (details.get('summary') or details.get('description')):
                warnings.append(f'{label}: senza summary né description')
    return errors, warnings


def check_code(content: str) -> list:
    warnings = []
    if BODY.search(content) and not VALIDATION.search(content):
        warnings.append("Il corpo della richiesta è usato senza una validazione riconoscibile")
    if WRITES.search(content) and not AUTH.search(content):
        warnings.append("Endpoint di scrittura: nessuna autenticazione in questo file, controlla che sia nel middleware")
    if LEAK.search(content):
        warnings.append("Lo stack dell'errore finisce nella risposta")
    return warnings


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    root = Path(sys.argv[1] if len(sys.argv) > 1 else '.').resolve()
    if not root.is_dir():
        print(json.dumps({'status': 'failed', 'message': 'Cartella inesistente'}))
        return 1
    checked = errors_found = warnings_found = 0
    for path in project_files(root):
        name = path.name.lower()
        if path.suffix in {'.json', '.yaml', '.yml'} and re.search(r'openapi|swagger', name):
            errors, warnings = check_spec(path)
        elif path.suffix in CODE and not re.search(r'\.(?:test|spec|d)\.|^test_|_test\.py$', name):
            content = path.read_text(encoding='utf-8', errors='replace')
            if not ENDPOINT.search(content):
                continue
            errors, warnings = [], check_code(content)
        else:
            continue
        checked += 1
        errors_found += len(errors)
        warnings_found += len(warnings)
        for label, items in (('ERRORE', errors), ('AVVISO', warnings)):
            for item in items:
                print(f'[{label}] {path.relative_to(root).as_posix()}: {item}')
    status = 'not_applicable' if not checked else 'failed' if errors_found else 'passed'
    message = f'{checked} file, {errors_found} errori, {warnings_found} avvisi' if checked else 'Nessun endpoint o specifica trovati'
    print(json.dumps({'script': 'api_validator', 'status': status, 'files_checked': checked,
                      'errors': errors_found, 'warnings': warnings_found, 'message': message},
                     indent=2, ensure_ascii=False))
    return 1 if status == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
