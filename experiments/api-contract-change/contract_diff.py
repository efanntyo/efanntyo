"""Bounded normalized-contract change checks; not an OpenAPI compatibility engine."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

METHODS = {'GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS'}
FIELDS = {'method', 'path', 'request_required', 'response_required'}


def validate(document):
    if not isinstance(document, dict) or set(document) != {'schema_version', 'operations'}:
        raise ValueError('contract requires only schema_version and operations')
    if type(document['schema_version']) is not int or document['schema_version'] != 1:
        raise ValueError('schema_version must be integer 1')
    if not isinstance(document['operations'], list):
        raise ValueError('operations must be a list')
    operations = {}
    for row in document['operations']:
        if not isinstance(row, dict) or set(row) != FIELDS:
            raise ValueError('operation requires method/path/request_required/response_required only')
        method, path = row['method'], row['path']
        if not isinstance(method, str) or method not in METHODS:
            raise ValueError('unsupported uppercase HTTP method')
        if not isinstance(path, str) or not re.fullmatch(r'/[A-Za-z0-9_/{\}.\-]*', path):
            raise ValueError('path must be a literal absolute path without query/URL/whitespace')
        key = (method, path)
        if key in operations:
            raise ValueError('duplicate method/path')
        fields = {}
        for side in ('request_required', 'response_required'):
            values = row[side]
            if (not isinstance(values, list)
                    or any(not isinstance(v, str) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', v) for v in values)
                    or len(set(values)) != len(values)):
                raise ValueError('required fields must be unique flat identifier names')
            fields[side] = frozenset(values)
        operations[key] = fields
    return operations


def compare(old, new):
    before, after = validate(old), validate(new)  # Validate both completely before diffing.
    findings = []

    def add(key, code, breaking, field=None):
        findings.append({'method': key[0], 'path': key[1], 'code': code,
                         'modeled_breaking': breaking, 'field': field})

    for key in sorted(before.keys() | after.keys()):
        if key not in after:
            add(key, 'operation_removed', True)
        elif key not in before:
            add(key, 'operation_added', False)
        else:
            for field in sorted(after[key]['request_required'] - before[key]['request_required']):
                add(key, 'request_requirement_added', True, field)
            for field in sorted(before[key]['response_required'] - after[key]['response_required']):
                add(key, 'response_guarantee_removed', True, field)
            for field in sorted(before[key]['request_required'] - after[key]['request_required']):
                add(key, 'request_requirement_removed', False, field)
            for field in sorted(after[key]['response_required'] - before[key]['response_required']):
                add(key, 'response_guarantee_added', False, field)
    return {'policy_version': 1, 'scope': 'normalized flat required-field contract only; no runtime/OpenAPI compatibility guarantee',
            'modeled_breaking_count': sum(r['modeled_breaking'] for r in findings), 'findings': findings}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON object key')
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path)
    args = parser.parse_args()
    try:
        old_bytes, new_bytes = args.old.read_bytes(), args.new.read_bytes()
        report = compare(json.loads(old_bytes, object_pairs_hook=unique_object),
                         json.loads(new_bytes, object_pairs_hook=unique_object))
        report['inputs_sha256'] = {'old': hashlib.sha256(old_bytes).hexdigest(),
                                  'new': hashlib.sha256(new_bytes).hexdigest()}
    except (ValueError, OSError, UnicodeError) as error:
        print(f'Contract check failed: {error}', file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, allow_nan=False))
    return 2 if report['modeled_breaking_count'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
