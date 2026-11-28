"""Bind every actual High/Critical header finding to the reviewed CNA scope."""
import json,sys
from pathlib import Path
review=json.loads((Path(__file__).resolve().parents[2]/'security/linux-libc-dev-review.json').read_bytes())
report=json.load(sys.stdin)
assert report.get('SchemaVersion')==2 and report.get('Results')
known={(row['cve'],row['severity']) for row in review['entries']}
assert len(known)==153 and review['package']['version']=='7.0.0-44.44'
count=0
for result in report['Results']:
 for finding in result.get('Vulnerabilities',[]):
  if finding['PkgName']!='linux-libc-dev' or finding['Severity'] not in ('HIGH','CRITICAL'):continue
  assert finding['InstalledVersion']==review['package']['version']
  assert finding['PkgIdentifier']['PURL']==review['package']['purl']
  assert not finding.get('FixedVersion')
  assert (finding['VulnerabilityID'],finding['Severity']) in known
  count+=1
print('EXACT_CNA_HEADER_REVIEW_OK actual_high_critical='+str(count))
