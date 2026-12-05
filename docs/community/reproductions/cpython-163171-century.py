"""Original isolated helper probe; no full CPython PR build is claimed.

Fetch the pinned file into a temporary location; upstream source is not vendored.
"""
import ast
import calendar
from datetime import date, timedelta
import hashlib
import sys
from urllib.request import urlopen

SHA = '6cad0c268317984f01d78d99d7627bb79d7a63c2'
URL = f'https://raw.githubusercontent.com/python/cpython/{SHA}/Lib/_pydatetime.py'
source = urlopen(URL, timeout=30).read()
assert hashlib.sha256(source).hexdigest() == '92e9f42ef3ecade41deca1112a2eeaee74539c58c28da815b39cca3625b46027'
tree = ast.parse(source)
names = {'_read_isoformat_component', '_parse_isoformat_date'}
selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
assert len(selected) == len(names)
ns = {'_is_leap': calendar.isleap,
      '_DAYS_BEFORE_MONTH': [-1] + [sum(calendar.monthrange(2001, m)[1] for m in range(1, month))
                                   for month in range(1, 13)]}
exec(compile(ast.Module(body=selected, type_ignores=[]), URL, 'exec'), ns)
parse = ns['_parse_isoformat_date']
count = 0
for year in (1900, 2000):
    length = 365 + calendar.isleap(year)
    for day in range(1, length + 1):
        expected = date(year, 1, 1) + timedelta(days=day - 1)
        for value in (f'{year}{day:03}', f'{year}-{day:03}'):
            assert date(*parse(value)) == expected, value
            count += 1
    for day in (0, length + 1):
        for value in (f'{year}{day:03}', f'{year}-{day:03}'):
            try:
                parse(value)
            except ValueError:
                pass
            else:
                raise AssertionError(value)
print(sys.version.split()[0], 'isolated pinned Python helpers:', count, 'ordinal dates passed; 8 invalid bounds rejected')
