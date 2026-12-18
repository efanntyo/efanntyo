"""Evaluate the bounded policy against enumerated field-presence semantics."""
from collections import Counter
from itertools import product
import hashlib
import json
from pathlib import Path
import sys
from contract_diff import compare
from explain import explain

ROOT = Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False)


def document(required):
    return {'schema_version': 1, 'operations': [] if required is None else [{
        'method': 'POST', 'path': '/probe', 'request_required': list(required[0]),
        'response_required': list(required[1])}]}


def admits(payload, required):
    return all(field in payload for field in required)


def oracle(old, new, payloads):
    """Infer each finding from accepted payloads, without the checker's set differences."""
    def finding(code, breaking, field=None):
        return {'method': 'POST', 'path': '/probe', 'code': code,
                'modeled_breaking': breaking, 'field': field}
    if old is None:
        return [] if new is None else [finding('operation_added', False)]
    if new is None:
        return [finding('operation_removed', True)]
    old_requests = [p for p in payloads if admits(p, old[0])]
    new_requests = [p for p in payloads if admits(p, new[0])]
    old_responses = [p for p in payloads if admits(p, old[1])]
    new_responses = [p for p in payloads if admits(p, new[1])]
    rows = []
    for required, accepted, code, breaking in (
            (new[0], old_requests, 'request_requirement_added', True),
            (old[1], new_responses, 'response_guarantee_removed', True),
            (old[0], new_requests, 'request_requirement_removed', False),
            (new[1], old_responses, 'response_guarantee_added', False)):
        for field in required:
            if any(field not in p for p in accepted):
                rows.append(finding(code, breaking, field))
    return rows


def evaluate(classifier=compare, explainer=explain):
    fields = ('a', 'b', 'c')
    payloads = [tuple(f for f, include in zip(fields, bits) if include)
                for bits in product((False, True), repeat=len(fields))]
    # Order by size, then names: deterministic regardless of set/hash iteration.
    payloads.sort(key=lambda p: (len(p), p))
    contracts = [None] + list(product(payloads, repeat=2))
    counts, gates = Counter(), Counter()
    trace = hashlib.sha256()
    cases = witness_count = 0
    for old, new in product(contracts, repeat=2):
        before, after = document(old), document(new)
        expected = oracle(old, new, payloads)
        report = classifier(before, after)
        expected_count = sum(r['modeled_breaking'] for r in expected)
        if (canonical(report['findings']) != canonical(expected)
                or canonical(report['modeled_breaking_count']) != canonical(expected_count)):
            raise ValueError(f'classification disagrees with enumerated semantics at case {cases}')
        result = explainer(before, after)
        if canonical(result['report']) != canonical(report):
            raise ValueError('witness classification differs')
        indices = [i for i, row in enumerate(expected) if row['modeled_breaking']]
        witnesses = result['witnesses']
        if canonical([w['finding_index'] for w in witnesses]) != canonical(indices):
            raise ValueError('witness coverage differs')
        for w, i in zip(witnesses, indices):
            f = expected[i]
            if f['code'] == 'operation_removed':
                if w['kind'] != 'operation_presence' or w['old_operation_present'] is not True or w['new_operation_present'] is not False:
                    raise ValueError('operation witness differs')
            else:
                request = f['code'] == 'request_requirement_added'
                side = 0 if request else 1
                payload = w['payload']
                if not isinstance(payload, dict):
                    raise ValueError('witness payload differs')
                old_ok, new_ok = admits(payload, old[side]), admits(payload, new[side])
                checks = {'old_required_satisfied': old_ok, 'new_required_satisfied': new_ok,
                          'missing_old_required': sorted(f for f in old[side] if f not in payload),
                          'missing_new_required': sorted(f for f in new[side] if f not in payload)}
                if (old_ok is not request or new_ok is not (not request)
                        or f['field'] in payload or canonical(w['checks']) != canonical(checks)
                        or w['kind'] != ('request_field_presence' if request else 'response_field_presence')):
                    raise ValueError('field witness disagrees with enumerated semantics')
        witness_count += len(witnesses)
        counts.update(row['code'] for row in expected)
        gates['modeled_breaking' if expected_count else 'no_modeled_breaking'] += 1
        trace.update((canonical({'old': before, 'new': after, 'findings': expected,
                                 'witnesses': witnesses}) + '\n').encode())
        cases += 1
    return {'schema_version': 1, 'synthetic': True, 'checks_passed': True,
            'protocol': {'fields': list(fields), 'payload_field_sets': len(payloads),
                         'contracts_per_side': len(contracts), 'method': 'POST', 'path': '/probe',
                         'policy': 'flat presence only; additional response fields allowed'},
            'cases_checked': cases, 'gate_counts': dict(sorted(gates.items())),
            'finding_counts': dict(sorted(counts.items())), 'witnesses_checked': witness_count,
            'ordered_case_evidence_sha256': trace.hexdigest(),
            'limit': 'Exhaustive only in this three-field single-operation presence universe; no OpenAPI, value/type, runtime or release-approval guarantee.'}


def main():
    try:
        report = evaluate()
        expected = json.loads((ROOT / 'finite-domain-output.json').read_text())
        if canonical(report) != canonical(expected):
            raise ValueError('saved finite-domain evidence differs')
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f'Finite-domain evaluation failed: {error}', file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, allow_nan=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
