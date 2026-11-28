"""Bind a published runtime to its exact successful native producer artifact."""
import json,re,sys


def verify(data):
    source, version = data['source'], data['version']
    if not re.fullmatch('[0-9a-f]{40}',source) or not re.fullmatch(r'v\d+\.\d+\.\d+',version):
        raise ValueError('Malformed producer or numeric version')
    if len(data['original'])!=1 or len(data['loaded'])!=1:
        raise ValueError('Ambiguous producer runtime')
    original,loaded=data['original'][0],data['loaded'][0]
    labels=original['Config']['Labels']
    if (labels['org.opencontainers.image.revision']!=source
            or labels['org.opencontainers.image.version'].removeprefix('v')!=version.removeprefix('v')):
        raise ValueError('Producer source/version differs')
    if original['Id']!=loaded['Id'] or original['RootFS']!=loaded['RootFS'] or original['Config']!=loaded['Config']:
        raise ValueError('Loaded runtime differs from the tested artifact')
    for key in ('raw','effective'):
        report=data[key]
        if report.get('SchemaVersion')!=2 or not report.get('Results'):
            raise ValueError('Missing actual image analysis')
        if report.get('Metadata',{}).get('ImageID')!=original['Id'] and report.get('ArtifactID')!=original['Id']:
            raise ValueError('Scan belongs to a different image')
        if any(result.get('Secrets') for result in report['Results']):
            raise ValueError('Secret findings remain')
    for result in data['effective']['Results']:
        for finding in result.get('Vulnerabilities',[]):
            if finding.get('Status')!='not_affected' and (finding.get('Severity') in ('HIGH','CRITICAL') or finding.get('FixedVersion')):
                raise ValueError('Applicable High/Critical or fixable finding remains')
    bom=data['bom']
    if bom.get('bomFormat')!='CycloneDX' or not bom.get('components'):
        raise ValueError('Compiled runtime SBOM is absent')
    return {'source':source,'version':version,'testedImageId':original['Id'],
            'exactArchiveLoaded':True,'scanImageBindingVerified':True}


if __name__=='__main__':
    if len(sys.argv)!=1:raise SystemExit('Use publication data through stdin')
    print(json.dumps(verify(json.load(sys.stdin))))
