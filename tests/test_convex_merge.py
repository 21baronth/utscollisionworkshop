import copy,threading,unittest
import numpy as np
from test_collision_union import box
from convex_merge import performance_merge,hull,intersection_volume
from physx_bridge import request,enc,dec
import struct

class ConvexMergeTests(unittest.TestCase):
    def test_touching_boxes_become_one_native_piece(self):
        shapes=[box((0,0,0),(50,50,50)),box((50,0,0),(100,50,50))];original=copy.deepcopy(shapes)
        merged,stats=performance_merge(shapes,0,0)
        self.assertEqual(stats['after'],1);self.assertEqual(merged[0]['kind'],'Convex');self.assertEqual(shapes,original)
        c=merged[0]['_cooked'];payload=b'\x01'+struct.pack('<III',1,1,0)+b'\x01'+dec(c['normal'])+b'\x01'+dec(c['mirrored'])
        self.assertEqual(request({'bulk':enc(payload)})['counts'],[1,1,0])
    def test_different_rotations_can_merge(self):
        shapes=[box((-20,-20,-20),(20,20,20)),box((-15,-20,-20),(25,20,20),rotation=(0,10,0))]
        merged,stats=performance_merge(shapes,3,10)
        self.assertEqual(stats['after'],1);self.assertTrue(merged[0].get('_cooked'))
    def test_cabin_does_not_become_solid(self):
        shapes=[box((0,0,0),(100,100,5)),box((0,0,5),(5,100,100)),box((95,0,5),(100,100,100)),box((0,0,100),(100,100,105))]
        merged,stats=performance_merge(shapes)
        for s in merged:
            from collision_core import shape_points
            p=hull(shape_points(s))['planes'];self.assertFalse(np.all(np.array([50,50,50])@p[:,:3].T+p[:,3]<0))
    def test_modes_and_cancel(self):
        shapes=[box((0,0,0),(50,50,50),'QueryOnly'),box((10,0,0),(60,50,50),'PhysicsOnly')]
        merged,stats=performance_merge(shapes);self.assertEqual(merged,shapes)
        cancel=threading.Event();cancel.set()
        with self.assertRaises(ValueError):performance_merge(shapes,cancel=cancel)

if __name__=='__main__':unittest.main(verbosity=2)
