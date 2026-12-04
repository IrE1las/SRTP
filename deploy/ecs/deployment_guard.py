"""Back up and compare server data without logging accounts or credentials."""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from uuid import UUID


DOCUMENTS = Path('knowledge-library/documents')


def readonly(path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest_file(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inspect_data(database, config):
    with closing(readonly(database)) as db:
        require(db.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'Database integrity check failed')
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        counts = {name: db.execute('SELECT count(*) FROM "' + name.replace('"', '""') + '"').fetchone()[0]
                  for name in tables}
        columns = [r[1] for r in db.execute('PRAGMA table_info(users)')]
        users = db.execute('SELECT * FROM users ORDER BY id').fetchall()
        require(users, 'Refusing to deploy over an empty account database')
        account_hash = hashlib.sha256(json.dumps([columns, users], default=str).encode()).hexdigest()
    return {'accounts': len(users), 'accounts_digest': account_hash, 'table_counts': counts,
            'config_digest': digest_file(config)}


def inspect_documents(database, runtime, destination=None):
    with closing(readonly(database)) as db:
        table = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='knowledge_documents'").fetchone()
        rows = db.execute('SELECT id, format, size, sha256 FROM knowledge_documents WHERE NOT builtin').fetchall() if table else []
    manifest = {}
    storage = runtime / DOCUMENTS
    for identifier, extension, size, expected in rows:
        require(str(UUID(identifier)) == identifier and extension in {'txt', 'md', 'pdf', 'docx', 'pptx'},
                'Invalid stored document identifier or format')
        relative = DOCUMENTS / f'{identifier}.{extension}'
        path = runtime / relative
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(runtime.resolve())
                and storage.resolve().is_relative_to(runtime.resolve()), f'Missing or invalid document: {relative}')
        if destination is not None:
            copied = destination / relative
            copied.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, copied)
            path = copied
        require(path.stat().st_size == size and digest_file(path) == expected, f'Document hash or size mismatch: {relative}')
        manifest[relative.as_posix()] = {'size': size, 'sha256': expected}
    return manifest


def capture(runtime, directory):
    """Capture after stopping writers, then publish the complete directory."""
    require(not directory.exists() and not directory.is_symlink(), 'Backup target already exists')
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory.parent) as scratch:
        staging = Path(scratch)
        database = staging / 'railway.db'
        with closing(readonly(runtime / 'railway.db')) as source, closing(sqlite3.connect(database)) as target:
            source.backup(target)
        shutil.copy2(runtime / 'server.env', staging / 'server.env')
        baseline = inspect_data(database, staging / 'server.env')
        baseline['documents'] = inspect_documents(database, runtime, staging)
        (staging / 'baseline.json').write_text(json.dumps(baseline, indent=2), encoding='utf8')
        require(not directory.exists() and not directory.is_symlink(), 'Backup target already exists')
        staging.rename(directory)
    print(json.dumps({'backup': str(directory), 'accounts': baseline['accounts'], 'integrity': 'ok'}))


def verify(runtime, directory):
    before = json.loads((directory / 'baseline.json').read_text(encoding='utf8'))
    after = inspect_data(runtime / 'railway.db', runtime / 'server.env')
    require(before['accounts_digest'] == after['accounts_digest'], 'Account data changed; do not switch traffic')
    require(before['config_digest'] == after['config_digest'], 'Server settings changed; do not switch traffic')
    for name, count in before['table_counts'].items():
        require(name in after['table_counts'], f'Existing table removed: {name}')
        require(after['table_counts'][name] >= count, f'Existing table lost records: {name}')
    documents = inspect_documents(runtime / 'railway.db', runtime)
    for name, record in before.get('documents', {}).items():
        require(documents.get(name) == record, f'Existing document changed: {name}')
    result = {'accounts_unchanged': True, 'server_settings_unchanged': True, 'existing_records_retained': True,
              'accounts': after['accounts'], 'lab_questions': after['table_counts'].get('lab_questions')}
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'verify'])
    parser.add_argument('--runtime', type=Path, default=Path('/app/.runtime'))
    parser.add_argument('--directory', type=Path, required=True)
    args = parser.parse_args()
    (capture if args.action == 'capture' else verify)(args.runtime, args.directory)
