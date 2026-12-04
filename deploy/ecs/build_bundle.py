"""Build and verify an ECS release from the current worktree."""

import argparse
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / '.runtime/ecs-sync-20261120'
BUNDLE_NAME = 'srtp-20261120.tar.gz'
MANIFEST_NAME = 'release-manifest.json'
FRONTEND_INPUTS = (
    'framework/frontend/index.html', 'framework/frontend/package.json', 'framework/frontend/package-lock.json',
    'framework/frontend/vite.config.js', 'framework/frontend/src', 'framework/frontend/public', 'ai_design/station', 'pictures',
)


def digest(stream):
    return hashlib.file_digest(stream, 'sha256').hexdigest()


def file_digest(path):
    with path.open('rb') as stream:
        return digest(stream)


def json_bytes(data):
    return json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')


def required_file(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink() or not path.is_file():
        raise ValueError(f'Missing or invalid release file: {relative}')
    return path


class EntryAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        url = attrs.get('src') if tag == 'script' else attrs.get('href') if tag == 'link' else None
        if url:
            parsed = urlsplit(url)
            if not parsed.scheme and not parsed.netloc and parsed.path:
                self.paths.add(unquote(parsed.path).lstrip('/'))


def frontend_files(dist, public):
    index = required_file(dist, 'index.html')
    manifest = json.loads(required_file(dist, '.vite/manifest.json').read_text(encoding='utf-8'))
    if not any(chunk.get('isEntry') for chunk in manifest.values()):
        raise ValueError('Vite build manifest has no entry')
    parser = EntryAssets()
    parser.feed(index.read_text(encoding='utf-8'))
    for chunk in manifest.values():
        if any(key not in manifest for field in ('imports', 'dynamicImports') for key in chunk.get(field, ())):
            raise ValueError('Vite manifest references a missing chunk')
        parser.paths.update([chunk['file'], *chunk.get('css', ()), *chunk.get('assets', ())])
    parser.paths.update(path.relative_to(public).as_posix() for path in public.rglob('*') if path.is_file())
    for relative in sorted(parser.paths):
        required_file(dist, relative)
    return {'web/' + p.relative_to(dist).as_posix(): required_file(dist, p.relative_to(dist))
            for p in dist.rglob('*') if p.is_file()}


def sources(root, dist):
    files = frontend_files(dist, root / 'framework/frontend/public')
    for name in ('framework/backend/app', 'framework/backend/scripts', 'ai_design/station', 'deploy/ecs'):
        for path in (root / name).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in {'.pyc', '.db', '.env'}:
                relative = path.relative_to(root).as_posix()
                files[relative] = required_file(root, relative)
    for name in ('framework/backend/main.py', 'framework/backend/requirements.lock.txt'):
        files[name] = required_file(root, name)
    for name, key in [('report_answer_references.json', 'sources'), ('report_topic_blueprint.json', 'reports'),
                      ('experiment_3_4_questions.json', 'reports')]:
        data = json.loads(files[f'ai_design/station/{name}'].read_text(encoding='utf-8'))
        for item in data[key]:
            relative = (item.get('path') or item['source']).replace(chr(92), '/')
            path = required_file(root, relative)
            if file_digest(path) != item['sha256'].lower():
                raise ValueError(f'Teaching source hash mismatch: {relative}')
            files[relative] = path
    return files


def check_bundle(bundle, metadata, extracted):
    with tarfile.open(bundle, 'r:gz') as archive:
        archive.extractall(extracted, filter='data')
    records = metadata['files']
    actual = {p.relative_to(extracted).as_posix() for p in extracted.rglob('*') if p.is_file()}
    if actual != {*records, MANIFEST_NAME}:
        raise ValueError('Release archive file list differs from the manifest')
    if json.loads((extracted / MANIFEST_NAME).read_text(encoding='utf-8')) != metadata:
        raise ValueError('Embedded release manifest differs from the build metadata')
    if any(file_digest(extracted / name) != expected for name, expected in records.items()):
        raise ValueError('Release archive failed verification after extraction')


def build(root, dist, output):
    revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    files = sources(root, dist)
    provenance = json.loads(required_file(dist, '.vite/srtp-build.json').read_text(encoding='utf-8'))
    expected = {}
    for name in FRONTEND_INPUTS:
        path = root / name
        for entry in path.rglob('*') if path.is_dir() else (path,):
            if entry.is_file():
                expected[entry.relative_to(root).as_posix()] = file_digest(entry)
    if provenance['git_head'] != revision or dict(provenance['inputs']) != expected:
        raise ValueError('Frontend build does not match this revision and its input files; rebuild it first')
    hashes = {name: file_digest(path) for name, path in sorted(files.items())}
    changed = subprocess.check_output(['git', '-C', str(root), 'status', '--porcelain', '-z'])
    metadata = {
        'git_head': revision,
        'working_tree_dirty': bool(changed),
        'backend_lock_sha256': hashes['framework/backend/requirements.lock.txt'],
        'frontend_lock_sha256': file_digest(root / 'framework/frontend/package-lock.json'),
        'frontend_build_sha256': hashlib.sha256(json_bytes({k: v for k, v in hashes.items() if k.startswith('web/')})).hexdigest(),
        'files': hashes,
    }
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / BUNDLE_NAME
    with tempfile.TemporaryDirectory(dir=output) as scratch:
        staging = Path(scratch)
        pending = staging / BUNDLE_NAME
        payload = json_bytes(metadata)
        with tarfile.open(pending, 'w:gz') as archive:
            for name, path in sorted(files.items()):
                archive.add(path, arcname=name, recursive=False)
            entry = tarfile.TarInfo(MANIFEST_NAME)
            entry.size = len(payload)
            archive.addfile(entry, io.BytesIO(payload))
        check_bundle(pending, metadata, staging / 'extracted')
        sidecar = staging / 'manifest.json'
        sidecar.write_bytes(json_bytes(hashes))
        checksum = file_digest(pending)
        # The archive and its authoritative embedded manifest publish as one file.
        pending.replace(bundle)
        sidecar.replace(output / 'manifest.json')
    return {'bundle': str(bundle), 'bytes': bundle.stat().st_size, 'files': len(hashes), 'sha256': checksum}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dist', type=Path, default=ROOT / 'framework/frontend/dist')
    parser.add_argument('--output', type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(json.dumps(build(ROOT, args.dist.resolve(), args.output.resolve())))
