"""Integration checks using the user's local assets; no game files are modified."""
import copy, tempfile, unittest
from pathlib import Path
from app_paths import game_root
from collision_core import *

GAME=game_root() / 'UnderTheSandREDUX/Content/Paks'

class RoundTrips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs=[]
        for path in GAME.glob('*.pak'):
            a=Archive(path)
            for n in a.meshes():
                if any(v in n for v in ['CamperMini_Body','Wagon_Body','SIERRA98_Body','SM_Trailer1_Body']):cls.docs.append(Document(a,n))
        if len(cls.docs)<4:raise RuntimeError('Expected four installed vehicle fixtures')
    def roundtrip(self,d,s):
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'collision_99_P.pak';d.export(path,s);b=Document(Archive(path),d.key)
            self.assertEqual(d.vertices,b.vertices);self.assertEqual(d.triangles,b.triangles)
            self.assertEqual(d.body[d.term+68:],b.body[b.term+68:])
            return b
    def test_unmodified_is_byte_identical(self):
        for d in self.docs:self.assertEqual(d.assets,d.build(d.shapes))
    def test_transforms_and_modes(self):
        for d in self.docs:
            with self.subTest(asset=d.key):
                s=copy.deepcopy(d.shapes);s[0]['center']=[12.5,-37.25,83.5];s[0]['rotation']=[15,27,-12];s[0]['scale']=[1.1,.9,1.3];s[0]['mode']='NoCollision';s[0]['mass']=False
                b=self.roundtrip(d,s);self.assertEqual(b.shapes[0]['center'],s[0]['center']);self.assertEqual(b.shapes[0]['mode'],'NoCollision');self.assertFalse(b.shapes[0]['mass'])
                for x,y in zip(b.shapes[0]['rotation'],s[0]['rotation']):self.assertAlmostEqual(x,y,places=4)
    def test_add_and_remove_primitives(self):
        for d in self.docs:
            s=copy.deepcopy(d.shapes)
            for kind in ('Box','Sphere','Capsule'):
                s.append({'kind':kind,'label':'Test '+kind,'raw':'','center':[2,3,4],'rotation':[10,20,30],'size':[23,45,67],'scale':[1,1,1],'Radius':17,'Length':38,'mode':'QueryOnly','mass':False,'vertices':[]})
            b=self.roundtrip(d,s)
            for kind in ('Box','Sphere','Capsule'):
                found=[x for x in b.shapes if x['kind']==kind][-1];self.assertEqual(found['center'],[2,3,4]);self.assertEqual(found['mode'],'QueryOnly')
                if kind=='Box':self.assertEqual(found['size'],[23,45,67])
                else:self.assertEqual(found['Radius'],17)
            self.roundtrip(b,[x for x in b.shapes if x['kind']=='Convex'])
    def test_invalid_edits_rejected(self):
        d=self.docs[0]
        for value in (float('nan'),float('inf'),-1):
            s=copy.deepcopy(d.shapes);s[0]['scale'][0]=value
            with self.assertRaises(ValueError):d.build(s)
        with self.assertRaises(ValueError):d.export(d.archive.path,d.shapes)
        if d.shapes[0]['kind']=='Convex':
            with self.assertRaises(ValueError):d.build(d.shapes[1:])

if __name__=='__main__':unittest.main(verbosity=2)
