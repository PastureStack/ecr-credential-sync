import copy,importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location('publication',Path(__file__).with_name('check-publication-input.py'))
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)


class PublicationBinding(unittest.TestCase):
    def setUp(self):
        image={'Id':'sha256:'+'1'*64,'RootFS':{'Layers':['sha256:'+'2'*64]},
               'Config':{'Labels':{'org.opencontainers.image.revision':'a'*40,'org.opencontainers.image.version':'v3.1.7'},'User':'10001'}}
        report={'SchemaVersion':2,'ArtifactID':image['Id'],'Results':[{'Target':'native-image','Vulnerabilities':[]}]}
        self.data={'source':'a'*40,'version':'v3.1.7','original':[image],'loaded':[copy.deepcopy(image)],
                   'raw':report,'effective':copy.deepcopy(report),'bom':{'bomFormat':'CycloneDX','components':[{'name':'stdlib','version':'1.27.4'}]}}

    def test_exact_native_archive_and_scan_pass(self):
        self.assertTrue(m.verify(self.data)['scanImageBindingVerified'])

    def test_rebuilt_image_with_stale_scan_is_rejected(self):
        self.data['raw']['ArtifactID']='sha256:'+'3'*64
        with self.assertRaises(ValueError):m.verify(self.data)

    def test_loaded_image_drift_is_rejected(self):
        self.data['loaded'][0]['Id']='sha256:'+'3'*64
        with self.assertRaises(ValueError):m.verify(self.data)

    def test_oci_tag_prefix_is_not_version_equality(self):
        self.data['version']='v3.1.70'
        with self.assertRaises(ValueError):m.verify(self.data)

    def test_foreign_producer_is_rejected(self):
        self.data['source']='b'*40
        with self.assertRaises(ValueError):m.verify(self.data)

    def test_high_fixable_and_secret_findings_are_rejected(self):
        for finding in ({'Severity':'HIGH'},{'Severity':'LOW','FixedVersion':'patched'}):
            data=copy.deepcopy(self.data);data['effective']['Results'][0]['Vulnerabilities']=[finding]
            with self.assertRaises(ValueError):m.verify(data)
        self.data['raw']['Results'][0]['Secrets']=[{'RuleID':'secret'}]
        with self.assertRaises(ValueError):m.verify(self.data)

    def test_empty_sbom_cannot_pass(self):
        self.data['bom']['components']=[]
        with self.assertRaises(ValueError):m.verify(self.data)


if __name__=='__main__':unittest.main()
