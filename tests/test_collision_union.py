import copy,unittest
import numpy as np
from collision_core import merge_all_collisions,quaternion,rotate

def box(lo,hi,mode='QueryAndPhysics',rotation=(0,0,0)):
    return dict(kind='Box',label='box',raw='',center=[(a+b)/2 for a,b in zip(lo,hi)],size=[b-a for a,b in zip(lo,hi)],rotation=list(rotation),scale=[1,1,1],mode=mode,mass=False,vertices=[])

def occupancy(shapes,points):
    hit=np.zeros(len(points),dtype=bool)
    for s in shapes:
        if s['kind']!='Box' or s['mode']=='NoCollision':continue
        q=quaternion(s['rotation']);inverse=(-q[0],-q[1],-q[2],q[3])
        local=np.array([rotate(p-np.array(s['center']),inverse) for p in points])
        hit|=np.all(np.abs(local)<np.array(s['size'])/2-1e-7,axis=1)
    return hit

class UnionTests(unittest.TestCase):
    def test_touching_boxes_condense(self):
        out,_=merge_all_collisions([box((0,0,0),(2,2,2)),box((2,0,0),(4,2,2))])
        self.assertEqual(len(out),1);self.assertEqual(out[0]['size'],[4,2,2])
    def test_cabin_and_opening_stay_empty(self):
        shapes=[box((0,0,0),(10,10,1)),box((0,0,1),(1,10,10)),box((9,0,1),(10,10,10)),box((0,0,10),(10,10,11)),box((0,0,0),(5,10,1))]
        out,_=merge_all_collisions(shapes)
        self.assertFalse(occupancy(out,[[5,5,5]])[0]);self.assertFalse(occupancy(out,[[5,.1,5]])[0])
        self.assertLess(len(out),len(shapes))
    def test_random_union_preserves_volume(self):
        rng=np.random.default_rng(6)
        for _ in range(12):
            shapes=[]
            for i in range(12):
                lo=rng.integers(0,8,3);hi=lo+rng.integers(1,5,3);shapes.append(box(lo,hi))
            original=copy.deepcopy(shapes);out,_=merge_all_collisions(shapes);pts=rng.random((2000,3))*12
            np.testing.assert_array_equal(occupancy(out,pts),occupancy(shapes,pts));self.assertEqual(shapes,original)
    def test_modes_rotations_and_disabled_preserved(self):
        shapes=[box((0,0,0),(2,2,2),mode='QueryOnly'),box((2,0,0),(4,2,2),mode='PhysicsOnly'),box((20,0,0),(22,2,2),mode='NoCollision'),box((0,0,0),(2,2,2),rotation=(15,30,20))]
        out,_=merge_all_collisions(shapes);self.assertEqual(out,shapes)

if __name__=='__main__':unittest.main(verbosity=2)
