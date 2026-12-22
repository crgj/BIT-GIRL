"""Publish the built site from main without checking out or changing the working tree."""
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
branch = 'refs/heads/gh-pages'
runtime = ['.nojekyll', 'index.html', 'motion.html', 'workshop.html',
           'assets/crest.svg', 'assets/Three-LICENSE.txt', 'assets/MediaPipe-LICENSE.txt', 'assets/v4']

def git(*args, env=None, data=None):
    return subprocess.check_output(['git', *args], cwd=root, input=data, env=env)

source = git('rev-parse', 'refs/heads/main').decode().strip()
files = git('ls-tree', '-rz', source + ':web', '--', *runtime)
names = {entry.split(b'\t')[1].decode() for entry in files.split(b'\0') if entry}
for item in runtime[:-1] + ['assets/v4/' + i for i in ('motion.js','detail.js','take.js','BL01.mp4','scene.json')]:
    if item not in names:
        raise SystemExit('Missing runtime file: ' + item)

with TemporaryDirectory() as tmp:
    env = {**os.environ, 'GIT_INDEX_FILE': str(Path(tmp) / 'index')}
    git('update-index', '-z', '--index-info', env=env, data=files)
    tree = git('write-tree', env=env).decode().strip()

old = git('ls-remote', 'origin', branch).split()
parents = []
if old:
    parent = old[0].decode()
    git('fetch', '--no-tags', 'origin', branch)
    if git('rev-parse', parent + '^{tree}').decode().strip() == tree:
        print('Site already current:', tree)
        raise SystemExit(0)
    parents = ['-p', parent]
commit = git('commit-tree', tree, *parents, '-m', 'Publish BL-01 from ' + source[:12]).decode().strip()
git('push', 'origin', commit + ':' + branch)
print('Published', len(names), 'files at', commit)
