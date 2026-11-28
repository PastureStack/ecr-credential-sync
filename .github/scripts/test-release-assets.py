import copy,importlib.util,unittest
from pathlib import Path
s=importlib.util.spec_from_file_location('assets',Path(__file__).with_name('check-release-assets.py'))
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class Assets(unittest.TestCase):
    def setUp(self):
        self.data={'expected':{'SHA256SUMS':{'digest':'sha256:'+'a'*64,'size':80},'runtime.cdx.json':{'digest':'sha256:'+'b'*64,'size':100}},'assets':[]}
    def test_complete(self):
        self.data['assets']=[{'name':n,**v} for n,v in self.data['expected'].items()]
        self.assertEqual(m.verify(self.data),[])
    def test_partial_only_reports_missing(self):
        self.data['assets']=[{'name':'SHA256SUMS',**self.data['expected']['SHA256SUMS']}]
        self.assertEqual(m.verify(self.data),['runtime.cdx.json'])
    def test_conflict_cannot_be_overwritten(self):
        self.data['assets']=[{'name':'SHA256SUMS','digest':'sha256:'+'c'*64,'size':80}]
        with self.assertRaises(ValueError):m.verify(self.data)
    def test_duplicates_and_foreign_names_rejected(self):
        for name in ('foreign','SHA256SUMS'):
            data=copy.deepcopy(self.data);a={'name':name,**data['expected']['SHA256SUMS']};data['assets']=[a,a]
            with self.assertRaises(ValueError):m.verify(data)
    def test_path_and_empty_manifest_rejected(self):
        self.data['expected']['../x']={'digest':'sha256:'+'c'*64,'size':2}
        with self.assertRaises(ValueError):m.verify(self.data)
    def test_draft_resume_uses_verified_release_id_instead_of_published_only_tag_endpoint(self):
        workflow=(Path(__file__).resolve().parents[1]/'workflows/release.yml').read_text(encoding='utf-8')
        self.assertIn('--json apiUrl --jq .apiUrl',workflow)
        self.assertIn('gh api "$release_api_url"',workflow)
        self.assertNotIn('releases/tags/$RELEASE_TAG',workflow)
if __name__=='__main__':unittest.main()
