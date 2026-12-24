"""Gli audit delle skill segnalano i difetti veri e lasciano passare il codice corretto."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / '.agents/skills'
A11Y = SKILLS / 'frontend-design/scripts/accessibility_checker.py'
UX = SKILLS / 'frontend-design/scripts/ux_audit.py'
API = SKILLS / 'api-patterns/scripts/api_validator.py'
SCHEMA = SKILLS / 'database-design/scripts/schema_validator.py'
STATUS = ROOT / '.agents/scripts/session_manager.py'

GOOD_COMPONENT = '''import { useGSAP } from "@gsap/react";
export function Menu({ items, onPick, rest }) {
  useGSAP(() => { gsap.to(".x", { x: 10 }); });
  return (
    <main>
      <img src="a.png" alt="" />
      {/* <img src="commentata.png"> */}
      <button type="button" onClick={() => onPick(1)}>Apri</button>
      <button onClick={(e) => e.stopPropagation()} aria-label="Chiudi"><Icon /></button>
      <label>Nome <input onChange={e => onPick(e.target.value)} /></label>
      <input id="email" onChange={e => onPick(e)} />
      <input {...rest} />
    </main>
  );
}
'''


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='ag-audit-test-')
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)

    def write(self, name, content):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')

    def run_script(self, script, *args, encoding='utf-8'):
        env = {**os.environ, 'PYTHONIOENCODING': encoding, 'PYTHONUTF8': '0'}
        result = subprocess.run([sys.executable, str(script), *args], capture_output=True, env=env, timeout=30)
        return result.returncode, result.stdout.decode('utf-8', 'replace'), result.stderr.decode('utf-8', 'replace')

    def report(self, script):
        code, out, err = self.run_script(script, str(self.project))
        self.assertEqual(err, '')
        return code, json.loads(out[out.index('{'):]), out

    # --- accessibilità
    def test_accessible_react_component_passes(self):
        self.write('src/Menu.tsx', GOOD_COMPONENT)
        code, report, out = self.report(A11Y)
        self.assertEqual((code, report['errors'], report['warnings']), (0, 0, 0), out)

    def test_real_accessibility_defects_fail(self):
        self.write('index.html', '<html><body>\n<img src="a.png">\n<input type="text">\n<button></button>\n'
                                 '<div role="button" onclick="go()">Vai</div></body></html>')
        code, report, out = self.report(A11Y)
        self.assertEqual((code, report['errors']), (1, 5), out)
        self.assertIn('index.html:2', out)

    def test_click_on_div_is_only_a_warning(self):
        self.write('a.jsx', '<div onClick={() => close()}>x</div>')
        code, report, out = self.report(A11Y)
        self.assertEqual((code, report['warnings']), (0, 1), out)

    # --- UX
    def test_style_choices_never_fail_ux_audit(self):
        self.write('a.css', '.a{color:#8B5CF6;transition:all 1s;font-family:Inter}')
        code, report, out = self.report(UX)
        self.assertEqual((code, report['issues']), (0, []), out)
        self.assertTrue(any('viola' in item for item in report['warnings']))

    def test_gsap_cleanup_is_recognised(self):
        self.write('Good.tsx', GOOD_COMPONENT + '\nuseEffect(() => {});')
        self.write('Bad.tsx', 'useEffect(() => { gsap.to(".x", { x: 1 }); }, []);')
        _, report, out = self.report(UX)
        cleanup = [item for item in report['warnings'] if 'cleanup' in item]
        self.assertEqual(len(cleanup), 1, out)
        self.assertTrue(cleanup[0].startswith('Bad.tsx'))

    def test_hidden_focus_fails_only_without_alternative(self):
        self.write('a.css', 'a{outline:none}')
        self.assertEqual(self.report(UX)[0], 1)
        self.write('b.css', 'a:focus-visible{outline:2px solid}')
        self.assertEqual(self.report(UX)[0], 0)

    # --- API
    def test_files_named_api_are_not_endpoints(self):
        self.write('src/apiClient.ts', 'export const API_URL = "/v1";')
        code, report, out = self.report(API)
        self.assertEqual((code, report['status']), (0, 'not_applicable'), out)

    def test_route_handler_is_checked_without_failing(self):
        self.write('app/api/users/route.ts', 'export async function POST(request) { const b = await request.json(); return save(b); }')
        code, report, out = self.report(API)
        self.assertEqual((code, report['files_checked'], report['warnings']), (0, 1, 2), out)

    def test_broken_openapi_fails(self):
        self.write('openapi.json', json.dumps({'openapi': '3.0.3', 'paths': {'/a': {'get': {'summary': 'x'}}}}))
        self.assertEqual(self.report(API)[0], 1)

    # --- schema
    def test_composite_index_covers_foreign_key(self):
        model = ('model Post {{\n  id Int @id\n  meta Json @default("{{}}")\n  userId Int\n'
                 '  user User @relation(fields: [userId], references: [id])\n{}}}\n')
        self.write('prisma/schema.prisma', model.format('  @@index([userId, id])\n'))
        self.assertEqual(self.report(SCHEMA)[1]['warnings'], [])
        self.write('prisma/schema.prisma', model.format(''))
        self.assertEqual(len(self.report(SCHEMA)[1]['warnings']), 1)

    # --- /status
    def test_status_works_on_a_cp1252_console(self):
        self.write('latex/main.tex', '')
        self.write('requirements.txt', 'scikit-learn\npandas\n')
        self.write('docs/PLAN-x.md', '- [x] uno\n- [ ] due\n')
        code, out, err = self.run_script(STATUS, 'status', str(self.project), encoding='cp1252')
        self.assertEqual((code, err), (0, ''))
        for expected in ('LaTeX', 'scikit-learn', '1 fatti, 1 da fare', '• due'):
            self.assertIn(expected, out)

    # --- test runner e smoke test
    def test_npm_placeholder_is_not_a_test(self):
        self.write('package.json', json.dumps({'scripts': {'test': 'echo "Error: no test specified" && exit 1'}}))
        code, report, out = self.report(SKILLS / 'test/scripts/test_runner.py')
        self.assertEqual((code, report['status']), (0, 'skipped'), out)

    @unittest.skipUnless(shutil.which('bash') and os.name == 'posix', 'bash necessario')
    def test_chain_step_shows_the_provider_error(self):
        tools = self.project / 'bin'
        self.write('start.png', 'x')
        for name, body in {'higgsfield': 'echo "credito esaurito"; exit 1', 'ffmpeg': 'exit 0', 'curl': 'exit 0'}.items():
            self.write(f'bin/{name}', f'#!/bin/sh\n{body}\n')
            (tools / name).chmod(0o755)
        result = subprocess.run(['bash', str(SKILLS / 'scroll-film/scripts/chain-step.sh'), str(self.project / 'out'), 'c1',
                                 str(self.project / 'start.png'), 'prompt'], capture_output=True, text=True, timeout=30,
                                env={**os.environ, 'PATH': f"{tools}{os.pathsep}{os.environ['PATH']}"})
        self.assertEqual(result.returncode, 1)
        self.assertIn('credito esaurito', result.stdout)


if __name__ == '__main__':
    unittest.main()
