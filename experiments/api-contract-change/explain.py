"""Field-presence counterexamples under the normalized manifest policy only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from contract_diff import compare, unique_object


def operations(document):
    # Call only after compare has validated both complete manifests.
    return {(r['method'], r['path']): r for r in document['operations']}


def presence(payload, old_required, new_required):
    if not isinstance(payload, dict):
        raise ValueError('witness payload must be an object')
    missing_old = sorted(set(old_required) - payload.keys())
    missing_new = sorted(set(new_required) - payload.keys())
    return {'old_required_satisfied': not missing_old, 'new_required_satisfied': not missing_new,
            'missing_old_required': missing_old, 'missing_new_required': missing_new}


def same_json(actual, expected):
    """Compare the checker's JSON-shaped data without Python numeric coercions."""
    if type(actual) is not type(expected):
        return False
    if isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(same_json(actual[k], v) for k, v in expected.items())
    if isinstance(expected, list):
        return len(actual) == len(expected) and all(same_json(a, b) for a, b in zip(actual, expected))
    return actual == expected


def verify(old, new, result):
    expected = compare(old, new)
    if not isinstance(result, dict) or type(result.get('witness_version')) is not int or result['witness_version'] != 1:
        raise ValueError('unsupported witness structure/version')
    if not same_json(result.get('report'), expected):
        raise ValueError('classification report differs')
    before, after = operations(old), operations(new)
    indices = [i for i, r in enumerate(expected['findings']) if r['modeled_breaking']]
    witnesses = result.get('witnesses')
    if (not isinstance(witnesses, list)
            or any(not isinstance(w, dict) or type(w.get('finding_index')) is not int for w in witnesses)
            or [w['finding_index'] for w in witnesses] != indices):
        raise ValueError('breaking findings must have one ordered witness each')
    for witness, i in zip(witnesses, indices):
        finding = expected['findings'][i]
        key, code = (finding['method'], finding['path']), finding['code']
        if code == 'operation_removed':
            if (witness.get('kind') != 'operation_presence' or key not in before or key in after
                    or witness.get('old_operation_present') is not True
                    or witness.get('new_operation_present') is not False):
                raise ValueError('operation witness does not prove removal')
            continue
        request = code == 'request_requirement_added'
        side = 'request_required' if request else 'response_required'
        if witness.get('kind') != ('request_field_presence' if request else 'response_field_presence'):
            raise ValueError('wrong witness direction')
        checks = presence(witness.get('payload'), before[key][side], after[key][side])
        claims = witness.get('checks')
        if (not isinstance(claims, dict)
                or any(type(claims.get(k)) is not bool for k in ('old_required_satisfied', 'new_required_satisfied'))
                or claims != checks):
            raise ValueError('witness claims differ from actual field presence')
        missing = checks['missing_new_required'] if request else checks['missing_old_required']
        if (checks['old_required_satisfied'] is not request
                or checks['new_required_satisfied'] is not (not request)
                or finding['field'] not in missing):
            raise ValueError('payload is not a counterexample for this finding')
    return True


def explain(old, new):
    report = compare(old, new)
    before, after = operations(old), operations(new)
    witnesses = []
    for i, finding in enumerate(report['findings']):
        if not finding['modeled_breaking']:
            continue
        key = (finding['method'], finding['path'])
        if finding['code'] == 'operation_removed':
            witnesses.append({'finding_index': i, 'kind': 'operation_presence',
                              'old_operation_present': True, 'new_operation_present': False})
            continue
        request = finding['code'] == 'request_requirement_added'
        side = 'request_required' if request else 'response_required'
        source = before[key] if request else after[key]
        payload = {name: 'synthetic' for name in sorted(source[side])}
        witnesses.append({'finding_index': i,
                          'kind': 'request_field_presence' if request else 'response_field_presence',
                          'payload': payload, 'checks': presence(payload, before[key][side], after[key][side])})
    result = {'witness_version': 1, 'report': report, 'witnesses': witnesses,
              'limit': 'Field presence only; placeholder values have no type/runtime validity guarantee.'}
    verify(old, new, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path)
    args = parser.parse_args()
    try:
        old_bytes, new_bytes = args.old.read_bytes(), args.new.read_bytes()
        result = explain(json.loads(old_bytes, object_pairs_hook=unique_object),
                         json.loads(new_bytes, object_pairs_hook=unique_object))
        result['inputs_sha256'] = {'old': hashlib.sha256(old_bytes).hexdigest(),
                                  'new': hashlib.sha256(new_bytes).hexdigest()}
    except (ValueError, OSError, UnicodeError) as error:
        print(f'Witness explanation failed: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, allow_nan=False))
    return 2 if result['report']['modeled_breaking_count'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
