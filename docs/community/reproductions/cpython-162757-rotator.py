import importlib.util
import json
import logging.handlers
from pathlib import Path
from tempfile import TemporaryDirectory

import argparse
parser=argparse.ArgumentParser(description='Check custom rotator destination against the issue reference sketch')
parser.add_argument('--reference',required=True,help='Local module containing the issue ReferenceFix class')
args=parser.parse_args()
spec=importlib.util.spec_from_file_location('reference',args.reference)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
observed={}
for label,cls in [('stdlib',logging.handlers.RotatingFileHandler),('issue_reference',module.ReferenceFix)]:
 with TemporaryDirectory() as d:
  path=Path(d)/'app.log';path.write_text('old\n')
  handler=cls(path,maxBytes=1,backupCount=2)
  handler.namer=lambda name:name+'.gz'
  destinations=[]
  def rotator(source,destination):
   destinations.append(Path(destination).name)
   Path(source).rename(destination)
  handler.rotator=rotator
  try:handler.doRollover()
  finally:handler.close()
  observed[label]=destinations
assert observed=={'stdlib':['app.log.1.gz'],'issue_reference':['app.log.rolling']},observed
print(json.dumps(observed))
