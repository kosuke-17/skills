#!/usr/bin/env python3
"""Store technology facts and determine cache reuse from allowed local file hashes."""
import argparse
import json
import os
from pathlib import Path
import tempfile

from discover import canonical, collect, digest


def fingerprint(assets):
    return digest({'engine': assets['discovery_engine_hash'], 'sources': assets['evidence_hash']})


def cache_status(root, cache_path):
    assets = collect(root)
    if assets['problems']:
        return {'status': 'incomplete', 'problems': assets['problems']}
    if not cache_path.exists():
        return {'status': 'missing'}
    cached = json.loads(cache_path.read_text(encoding='utf-8'))
    if (cached.get('schema_version') != 1 or not isinstance(cached.get('technologies'), list)
            or cached.get('source_fingerprint') != fingerprint(assets)):
        return {'status': 'stale'}
    return {'status': 'reusable', 'technology_count': len(cached['technologies'])}


def save_cache(root, cache_path, extracted):
    assets = collect(root)
    if assets['problems']:
        raise ValueError('Cannot save a reusable cache with unreadable inputs')
    hashes = {item['path']: item['sha256'] for item in assets['files']}
    technologies = extracted['technologies']
    if not isinstance(technologies, list):
        raise ValueError('technologies must be an array')
    normalized = []
    for item in technologies:
        if (not isinstance(item.get('name'), str) or not item['name']
                or item.get('kind') not in ('library', 'framework', 'runtime', 'hosting', 'other')
                or item.get('dependency_scope') not in ('production', 'development', 'unknown', 'not_applicable')
                or 'version' not in item or (item['version'] is not None and not isinstance(item['version'], str))):
            raise ValueError('Technology identity, kind, scope, and version are required')
        evidence = item.get('evidence')
        if not isinstance(evidence, list) or not evidence:
            raise ValueError('Each technology requires local evidence')
        normalized_evidence = []
        for entry in evidence:
            path = entry.get('path')
            if path not in hashes or not isinstance(entry.get('location'), str) or not entry['location']:
                raise ValueError('Evidence must name an allowed file and its location')
            if 'sha256' in entry and entry['sha256'] != hashes[path]:
                raise ValueError('Evidence content changed during technology extraction')
            normalized_evidence.append(dict(entry, sha256=hashes[path]))
        normalized.append(dict(item, evidence=sorted(normalized_evidence, key=canonical)))
    value = {'schema_version': 1, 'source_fingerprint': fingerprint(assets),
             'technologies': sorted(normalized, key=canonical),
             'assets': assets}
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    # Publish one complete JSON file rather than leaving a partial cache after interruption.
    handle, temporary = tempfile.mkstemp(dir=str(cache_path.parent), prefix='.technology-cache-')
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as stream:
            stream.write(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
        os.replace(temporary, cache_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status', 'save'))
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--technologies', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error('対象ディレクトリが見つかりません')
    try:
        if args.action == 'status':
            value = cache_status(root, args.cache)
        else:
            if args.technologies is None:
                parser.error('saveには--technologiesが必要です')
            extracted = json.loads(args.technologies.read_text(encoding='utf-8'))
            cached = save_cache(root, args.cache, extracted)
            value = {'status': 'saved', 'technology_count': len(cached['technologies'])}
    except (ValueError, KeyError, TypeError, OSError):
        parser.exit(2, 'キャッシュの形式・根拠ファイル・読み取り状態を確認してください。\n')
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
