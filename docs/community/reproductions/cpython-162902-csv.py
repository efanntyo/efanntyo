"""Original AI-assisted CSV continuation probe; no upstream implementation copied."""
import csv
import json
import platform

rows = []
for newline in ('\r', '\n'):
    for strict in (False, True):
        for continuation in ('empty', 'delimiter'):
            lines = (['a^' + newline, '', 'b'] if continuation == 'empty'
                     else ['a^' + newline, ',b', 'c,d'])
            try:
                result = {'rows': list(csv.reader(lines, escapechar='^', strict=strict))}
            except csv.Error as error:
                result = {'error': str(error)}
            rows.append({'newline': newline, 'strict': strict,
                         'continuation': continuation, 'input': lines, **result})
print(json.dumps({'python': platform.python_version(), 'platform': platform.system(),
                  'patched_runtime': False, 'cases': rows}, indent=2))
