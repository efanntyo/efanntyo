import argparse,contextlib,io,json,sys
results=[]
for required in [False,True]:
 parser=argparse.ArgumentParser(prog='demo')
 group=parser.add_mutually_exclusive_group(required=required)
 group.add_argument('a',nargs='?');group.add_argument('b',nargs='?')
 cases=[]
 for argv in [[],['one'],['one','two']]:
  with contextlib.redirect_stderr(io.StringIO()):
   try:cases.append({'argv':argv,'result':vars(parser.parse_args(argv))})
   except SystemExit as e:cases.append({'argv':argv,'exit':e.code})
 results.append({'required':required,'usage':parser.format_usage().strip(),'cases':cases})
assert results[1]['usage']=='usage: demo [-h] (a | b)'
assert results[0]['usage']=='usage: demo [-h] [a | b]'
assert results[1]['cases']==[{'argv':[],'exit':2},{'argv':['one'],'result':{'a':'one','b':None}},{'argv':['one','two'],'exit':2}]
print(json.dumps({'python':sys.version.split()[0],'results':results},indent=2))
