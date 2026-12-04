"""Original AI-assisted installed-runtime doctest flag restoration control."""
import doctest
import json
import platform

runner = doctest.DebugRunner(verbose=False, optionflags=doctest.ELLIPSIS)
parser = doctest.DocTestParser()
first = parser.get_doctest(">>> raise ValueError('boom')  # doctest: -ELLIPSIS\n", {}, 'first', None, 0)
try:
    runner.run(first)
except doctest.UnexpectedException:
    pass
else:
    raise AssertionError('Expected UnexpectedException')
after = runner.optionflags
second = parser.get_doctest(">>> print('actual')\na...\n", {}, 'second', None, 0)
try:
    runner.run(second)
except doctest.DocTestFailure:
    outcome = 'DocTestFailure'
else:
    outcome = 'passed'
print(json.dumps({'python': platform.python_version(), 'initial_flags': doctest.ELLIPSIS,
                  'flags_after_unexpected_exception': after, 'second_test': outcome,
                  'full_pr_module': False}))
