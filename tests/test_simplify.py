import copy,threading,unittest
from collision_simplify import simplify,bounds
from test_collision_union import box

class SimplifyTests(unittest.TestCase):
    def test_target_and_source(self):
        shapes=[box((i*20,0,0),(30,20,20)) for i in range(20)]
        before=copy.deepcopy(shapes)
        result,stats=simplify(shapes,4)
        self.assertEqual(stats['after'],4);self.assertEqual(shapes,before)
        for old in shapes:
            lo,hi=bounds(old)
            self.assertTrue(any(all(a<=x and y<=b for a,b,x,y in zip(*bounds(new),lo,hi)) for new in result))
    def test_group_floor_and_noop(self):
        a=box((0,0,0),(20,20,20));b=copy.deepcopy(a);b['mode']='QueryOnly'
        result,stats=simplify([a,b,a,b],1)
        self.assertEqual(stats['after'],2)
        self.assertEqual({s['mode'] for s in result},{a['mode'],b['mode']})
        self.assertEqual(simplify([a],12)[0],[a])
    def test_cancel_and_invalid(self):
        event=threading.Event();event.set()
        with self.assertRaises(ValueError):simplify([],12,event)
        for n in (0,257,1.5):
            with self.assertRaises(ValueError):simplify([],n)
    def test_capsule_bounds(self):
        s=dict(kind='Capsule',Radius=5,Length=20,center=[0,0,0],rotation=[45,20,0])
        lo,hi=bounds(s)
        self.assertTrue(all(a<=-5 and b>=5 for a,b in zip(lo,hi)))

if __name__=='__main__':unittest.main()
