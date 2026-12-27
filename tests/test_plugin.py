import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / 'docs/reference/manual'


class Hook(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='Plugin Root ')
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(ROOT / 'hooks', self.root / 'hooks')
        config = json.loads((self.root / 'hooks/hooks.json').read_text())
        entry, = config['hooks']['PreToolUse']
        self.assertEqual(entry['matcher'], 'Bash')
        self.command = entry['hooks'][0]['command']

    def run_hook(self, payload, path=os.environ['PATH']):
        return subprocess.run(
            ['/bin/bash', '-c', self.command], input=payload, text=True,
            env={'PATH': path, 'CLAUDE_PLUGIN_ROOT': str(self.root)},
            capture_output=True, timeout=5, check=True,
        ).stdout

    def assert_ask(self, output):
        response = json.loads(output)['hookSpecificOutput']
        self.assertEqual(response['hookEventName'], 'PreToolUse')
        self.assertEqual(response['permissionDecision'], 'ask')
        self.assertTrue(response['permissionDecisionReason'])
        self.assertNotIn('dummy-private-value', output)

    def test_commands(self):
        for command in [
            'hcloud server delete dummy-private-value', 'hcloud server rebuild --image x 42',
            'hcloud zone import-zonefile --zonefile test example.org',
            'hcloud zone rrset set-records example.org www A',
            'hcloud zone remove-records example.org www A',
            'hcloud storage-box disable-snapshot-plan 42',
            'hcloud server enable-protection 42 delete && hcloud server reset 42',
            'hcloud server ' + chr(92) + '\nshutdown 42',
            'hcloud server de' + chr(92) + '\nlete 42',
            'hcloud server\npoweroff 42', 'hcloud firewall replace-rules --rules-file rules 42',
            '/usr/bin/hcloud --context test volume disable-protection 42 delete',
            'hcloud storage-box rollback-snapshot --snapshot test 42',
        ]:
            with self.subTest(command=command):
                self.assert_ask(self.run_hook(json.dumps({'tool_input': {'command': command}})))

    def test_sensitive_manual_commands(self):
        prefixes = ('delete', 'disable-', 'remove-', 'detach', 'replace-', 'reset',
                    'rollback-', 'import-', 'set-records', 'unassign', 'poweroff',
                    'shutdown', 'rebuild', 'reboot')
        for page in MANUAL.glob('hcloud_*.md'):
            command = page.stem.replace('_', ' ')
            if command.split()[-1].startswith(prefixes):
                with self.subTest(command=command):
                    self.assert_ask(self.run_hook(json.dumps({'tool_input': {'command': command}})))

    def test_no_intervention(self):
        for command in ['ls', 'hcloud server list', 'hcloud server enable-protection 42 delete rebuild',
                        'hcloud server describe delete-me', 'hcloud server list --selector role=web']:
            with self.subTest(command=command):
                self.assertEqual(self.run_hook(json.dumps({'tool_input': {'command': command}})), '')

    def test_unreadable(self):
        for payload in ['bad json', '{}', '', '{"tool_input":{"command":42}}', '{}{}']:
            self.assert_ask(self.run_hook(payload))
        data = json.dumps({'tool_input': {'command': 'hcloud server delete 42'}})
        (self.root / 'bash').symlink_to('/bin/bash')
        self.assert_ask(self.run_hook(data, path=str(self.root)))


def columns(text):
    section = text.partition('Columns:\n')[2].partition('\n\n')[0]
    return set(re.findall(r'^ - (\w+)', section, re.M))


def flags(text):
    # Removal notices and examples also mention flags.
    return set(re.findall(r'^ +(?:-\w, )?(--[\w-]+)', text, re.M))


class Documentation(unittest.TestCase):
    def test_http_timeout_preference(self):
        for page in (ROOT / 'skills/hcloud-setup/SKILL.md', MANUAL / 'hcloud_config.md'):
            with self.subTest(page=page.name):
                table = page.read_text().replace('`', '').replace(r'\_', '_')
                self.assertRegex(table, r'(?m)^\| http-timeout \| [^|]+ \| duration \| http_timeout \| HCLOUD_HTTP_TIMEOUT \|')

    def test_skill_columns(self):
        for skill in (ROOT / 'skills').glob('*/SKILL.md'):
            command = None
            for line in skill.read_text().splitlines():
                if line.startswith('hcloud '):
                    command = line.split(' [')[0].replace(' ', '_')
                if line.startswith('Columns: '):
                    with self.subTest(skill=skill.parent.name, command=command):
                        page = MANUAL / f'{command}.md'
                        listed = line.removeprefix('Columns: ').replace('`', '').split(', ')
                        self.assertEqual(set(listed), columns(page.read_text()))

    def test_manifests(self):
        plugin, = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text())['plugins']
        manifest = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
        for key in ['name', 'version']:
            self.assertEqual(plugin[key], manifest[key])

    def test_index(self):
        index = (ROOT / 'skills/hcloud-reference/SKILL.md').read_text()
        self.assertEqual(set(re.findall(r'`(hcloud[\w-]*\.md)`', index)),
                         {p.name for p in MANUAL.glob('*.md')})

    def test_credentials(self):
        for path in ['skills/hcloud-setup/SKILL.md', 'docs/tutorials/setup-hcloud-cli.md']:
            guide = (ROOT / path).read_text()
            self.assertNotIn('sudo tar', guide)
            self.assertNotIn('-e HCLOUD_TOKEN=', guide)
            self.assertIn('sha256sum --check', guide)
        for page in MANUAL.glob('hcloud_storage-box*.md'):
            if '--password ' in page.read_text():
                self.assertIn('process arguments', page.read_text())

    @unittest.skipUnless(os.environ.get('CHECK_HCLOUD_HELP'), 'optional installed CLI comparison')
    def test_cli_help(self):
        # Only inspect local help. Never load the operator's context.
        cli = shutil.which('hcloud')
        self.assertIsNotNone(cli)
        env = {'HOME': '/var/empty', 'HCLOUD_CONFIG': os.devnull}
        pages = {p.stem for p in MANUAL.glob('*.md')}
        commands = {'hcloud'}
        for name in sorted(pages):
            with self.subTest(page=name):
                parts = name.split('_')[1:]
                help_text = subprocess.check_output([cli, 'help', *parts], env=env, text=True, timeout=5)
                manual = (MANUAL / f'{name}.md').read_text()
                self.assertIn('Usage:', help_text)
                self.assertEqual(flags(manual), flags(help_text))
                self.assertEqual(columns(manual), columns(help_text))

                # Cobra groups children under headings such as Resources and Members.
                usage = help_text.partition('Usage:')[2].partition('Flags:')[0]
                if '[command]' in usage:
                    for child in re.findall(r'^  ([a-z0-9-]+) +\S', usage, re.M):
                        if child not in ('hcloud', 'help'):
                            commands.add(f'{name}_{child}')
        self.assertEqual(pages, commands)
