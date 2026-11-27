#!/usr/bin/env python3
"""Read-only, deterministic discovery. Only hashes and indicator locations leave this process."""
import argparse
import fnmatch
import hashlib
import json
import os
import re
import stat
from pathlib import Path

SCHEMA = 1
PRUNE = set('''.git node_modules vendor bower_components dist build out .next .nuxt
.svelte-kit coverage .cache tmp log logs uploads upload storage .ssh .aws .gnupg
.venv venv __pycache__ .tox .gradle target bin obj .bundle .terraform'''.split())
EXCLUDE = '''.env .env.* *.env *.pem *.key *.p12 *.pfx *.keystore id_rsa* id_ed25519*
id_dsa* id_ecdsa* .netrc .npmrc .pypirc *credential* *secret* *service-account*
*.sqlite *.sqlite3 *.db *.sql *.dump *.bak *.backup'''.split()
MANIFESTS = '''package.json package-lock.json npm-shrinkwrap.json pnpm-lock.yaml
pnpm-workspace.yaml yarn.lock bun.lock bun.lockb Gemfile Gemfile.lock *.gemspec
composer.json composer.lock pyproject.toml uv.lock poetry.lock Pipfile Pipfile.lock
requirements*.txt go.mod go.sum Cargo.toml Cargo.lock pom.xml build.gradle
build.gradle.kts gradle.lockfile packages.lock.json *.csproj *.fsproj global.json'''.split()
LOCKS = set('''package-lock.json npm-shrinkwrap.json pnpm-lock.yaml yarn.lock bun.lock
bun.lockb Gemfile.lock composer.lock uv.lock poetry.lock Pipfile.lock go.mod
Cargo.lock gradle.lockfile packages.lock.json'''.split())
RUNTIME = '''.nvmrc .node-version .ruby-version .php-version .python-version .tool-versions
Dockerfile Dockerfile.* docker-compose.y*ml compose.y*ml .dockerignore Procfile
vercel.json netlify.toml fly.toml render.yaml app.yaml serverless.y*ml'''.split()
FRAMEWORK = '''next.config.* middleware.ts middleware.js proxy.ts proxy.js vite.config.*
nuxt.config.* astro.config.* svelte.config.* tsconfig.json config.ru'''.split()
CODE = set('.js .jsx .ts .tsx .mjs .cjs .vue .svelte .rb .php .py .go .rs .java .kt .cs .fs .c .cpp .h .html'.split())
INDICATORS = {
    'server_actions': re.compile(r'''["']use server["']'''),
    'use_cache': re.compile(r'''["']use cache["']'''),
    'next_og': re.compile(r'next/og'),
    'next_image': re.compile(r'next/image'),
    'file_upload': re.compile(r'formidable|multer|busboy'),
    'session': re.compile(r'iron-session|next-auth|@auth/'),
}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def engine_hash():
    directory = Path(__file__).parent
    names = ('discover.py', 'technology_cache.py')
    return digest({name: hashlib.sha256((directory / name).read_bytes()).hexdigest() for name in names})


def excluded(name):
    return name in PRUNE or any(fnmatch.fnmatchcase(name.lower(), x) for x in EXCLUDE)


def matches(name, patterns):
    return any(fnmatch.fnmatchcase(name, x) for x in patterns)


def safe_read(root, relative):
    path = root / relative
    # No symlinks, including parent directories. Never follow a link outside the product.
    for part in [path] + list(path.parents):
        if part == root:
            break
        if part.is_symlink():
            raise ValueError('symbolic link')
    fd = os.open(str(path), os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0))
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError('not a regular file')
        if info.st_size > 16 * 1024 * 1024:
            raise ValueError('size limit')
        with os.fdopen(fd, 'rb', closefd=False) as stream:
            data = stream.read(16 * 1024 * 1024 + 1)
        if len(data) > 16 * 1024 * 1024:
            raise ValueError('size limit')
        return data
    finally:
        os.close(fd)


def collect(root):
    root = root.resolve()
    files, indicators, problems = [], [], []
    def walk_error(_):
        problems.append({'kind': 'directory_unreadable'})
    for current, dirs, names in os.walk(root, followlinks=False, onerror=walk_error):
        dirs[:] = sorted(d for d in dirs if not excluded(d) and not (Path(current) / d).is_symlink())
        for name in sorted(names):
            if excluded(name):
                continue
            path = Path(current) / name
            if path.is_symlink():
                continue
            relative = path.relative_to(root).as_posix()
            parts = Path(relative).parts
            categories = []
            if matches(name, MANIFESTS):
                categories.append('manifests_and_lockfiles')
            if matches(name, RUNTIME) or ('.github' in parts and 'workflows' in parts and path.suffix in ('.yml', '.yaml')):
                categories.append('runtime_and_hosting')
            if matches(name, FRAMEWORK):
                categories.append('framework_config')
            if (('app' in parts and matches(name, ['page.*', 'layout.*', 'route.*']))
                    or 'pages' in parts or ('routes' in parts and path.suffix in ('.rb', '.php'))
                    or relative.endswith('config/routes.rb')):
                categories.append('routes')
            if path.suffix in CODE:
                categories.append('source')
            if not categories:
                continue
            try:
                data = safe_read(root, relative)
            except (OSError, ValueError):
                problems.append({'kind': 'file_unreadable_or_too_large', 'path': relative})
                continue
            files.append({'path': relative, 'categories': sorted(categories),
                          'sha256': hashlib.sha256(data).hexdigest()})
            if path.suffix in CODE and b'\0' not in data:
                for number, line in enumerate(data.decode('utf-8', errors='replace').splitlines(), 1):
                    for label, pattern in INDICATORS.items():
                        if pattern.search(line):
                            indicators.append({'feature': label, 'path': relative, 'line': number})
    files.sort(key=lambda x: x['path'])
    indicators.sort(key=lambda x: (x['feature'], x['path'], x['line']))
    problems.sort(key=canonical)
    dependency_inputs = [f for f in files if any(c in f['categories'] for c in
                         ('manifests_and_lockfiles', 'runtime_and_hosting', 'framework_config'))]
    return {'schema_version': SCHEMA, 'discovery_engine_hash': engine_hash(), 'files': files, 'feature_indicators': indicators,
            'problems': problems, 'dependency_inputs_hash': digest(dependency_inputs),
            'evidence_hash': digest({'files': files, 'indicators': indicators, 'problems': problems})}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error('対象ディレクトリが見つかりません')
    print(json.dumps(collect(root), ensure_ascii=False, sort_keys=True, indent=2))
