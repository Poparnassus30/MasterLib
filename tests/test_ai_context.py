"""Real Git fixture tests for offline context construction, no runtime dependency."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from mastercontext import AIContextBuilder, ContextBuildError
from mastercontext.builder import active_markdown


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def git(self, repo, *args):
        return subprocess.run(['git', '-C', str(repo), *args], check=True, capture_output=True, text=True).stdout

    def repo(self, name, text='# Rules\n\nActive\n', *, path='docs/rules.md', required=True, extra=False):
        repo = self.root / name
        (repo / 'docs').mkdir(parents=True)
        self.git(repo, 'init', '-q')
        (repo / 'docs/rules.md').write_text(text)
        (repo / 'docs/index.md').write_text('# Index\n| D17 | A |\n| D19 | B |\n')
        entries=[dict(path=path, priority=0, required=required, shared=True),dict(path='docs/index.md', priority=2, required=True, shared=True, mode='diagnostic')]
        if extra:
            (repo/'docs/extra.md').write_text('X'*10_000)
            entries.append(dict(path='docs/extra.md',priority=3,required=False))
        (repo/'docs/context.json').write_text(json.dumps(dict(schema=1,project=name,documents=entries)))
        self.git(repo,'add','.');self.git(repo,'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','fixture')
        return repo

    def test_committed_only_and_diagnostic(self):
        r=self.repo('one','# Rules\nActive\n\n> ["\n> inactive\n> "]\n')
        (r/'docs/rules.md').write_text('LOCAL SECRET')
        (r/'UNTRACKED').write_text('UNTRACKED SECRET')
        ctx=AIContextBuilder().build([r],diagnostic='D17')
        md=ctx.to_markdown()
        self.assertIn('Active',md);self.assertNotIn('inactive',md);self.assertNotIn('LOCAL SECRET',md);self.assertNotIn('UNTRACKED SECRET',md)
        self.assertIn('| D17 | A |',md);self.assertNotIn('| D19 | B |',md)
        self.assertTrue(ctx.repositories[0].dirty);self.assertEqual(ctx.repositories[0].commit,self.git(r,'rev-parse','HEAD').strip())
        self.assertEqual(len(json.loads(ctx.to_json())['sections']),2)

    def test_identical_and_divergent_documents(self):
        a=self.repo('one');b=self.repo('two');c=self.repo('three','# Rules\nDifferent\n')
        ctx=AIContextBuilder().build([a,b]);self.assertEqual(len(ctx.sections),2);self.assertEqual(len(ctx.sections[0].sources),2)
        ctx=AIContextBuilder().build([a,c]);self.assertEqual(len(ctx.sections),3);self.assertTrue(any('divergent' in w for w in ctx.warnings))

    def test_budget_and_unknown_diagnostic(self):
        r=self.repo('one',extra=True)
        ctx=AIContextBuilder().build([r],max_chars=3000);self.assertLessEqual(len(ctx.to_markdown()),3000);self.assertTrue(any('extra.md' in o for o in ctx.omitted))
        with self.assertRaises(ContextBuildError):AIContextBuilder().build([r],diagnostic='D99')
        with self.assertRaises(ContextBuildError):AIContextBuilder().build([r],max_chars=1000)

    def test_reject_outside_and_symlink(self):
        r=self.repo('one',path='docs/../secret.md')
        with self.assertRaises(ContextBuildError):AIContextBuilder().build([r])
        r=self.repo('two',path='docs/link.md');(r/'docs/link.md').symlink_to('rules.md');self.git(r,'add','.');self.git(r,'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','symlink')
        with self.assertRaises(ContextBuildError):AIContextBuilder().build([r])

    def test_archives_and_fenced_markers(self):
        self.assertEqual(active_markdown('A\n> ["\n> old\n> "]\nB'),'A\nB')
        self.assertIn('> ["',active_markdown('```\n> ["\n```'))
        with self.assertRaises(ContextBuildError):active_markdown('A\n> ["\nold')

    def test_duplicate_repo(self):
        r=self.repo('one')
        with self.assertRaises(ContextBuildError):AIContextBuilder().build([r,r])
