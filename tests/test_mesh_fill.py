import unittest,threading
from mesh_fill import generate_collision,generate_compact_collision,condense_grid,FillCancelled

def cube(lo=(0,0,0),hi=(100,100,100),open_top=False):
    v=[(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
    faces=[(0,4,6,2),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
    if not open_top:faces.append((1,3,7,5))
    return v,[t for a,b,c,d in faces for t in ((a,b,c),(a,c,d))]

def combine(*meshes):
    vertices=[];triangles=[]
    for v,t in meshes:triangles.extend(tuple(i+len(vertices) for i in face) for face in t);vertices.extend(v)
    return vertices,triangles

def contains(boxes,point):
    return any(all(abs(x-c)<s/2-1e-7 for x,c,s in zip(point,b['center'],b['size'])) for b in boxes)

class MeshFillTests(unittest.TestCase):
    def test_condensation_preserves_exact_union(self):
        import numpy as np
        rng=np.random.default_rng(27)
        for _ in range(20):
            grid=rng.random((7,8,6))>.35;boxes,baseline=condense_grid(grid);result=np.zeros_like(grid)
            for a,b in boxes:result[tuple(slice(x,y) for x,y in zip(a,b))]=True
            self.assertTrue(np.array_equal(grid,result));self.assertLessEqual(len(boxes),baseline)
    def test_compact_budget_and_exact_mode(self):
        mesh=combine(cube((0,0,0),(200,50,50)),cube((0,50,0),(50,200,50)))
        boxes,stats=generate_compact_collision(*mesh,10,target_boxes=1)
        self.assertLessEqual(len(boxes),1);self.assertTrue(stats['coarsened']);self.assertGreater(stats['cell_size'],10)
        exact,stats=generate_compact_collision(*mesh,10,target_boxes=0)
        self.assertEqual(stats['cell_size'],10);self.assertFalse(contains(exact,(105,105,25)))
    def test_existing_boxes_and_repeat_are_preserved(self):
        boxes,_=generate_collision(*cube(),10)
        import copy
        original=copy.deepcopy(boxes)
        added,stats=generate_collision(*cube(),10,existing_shapes=boxes)
        self.assertEqual(added,[]);self.assertEqual(stats['covered_cells'],1000);self.assertEqual(boxes,original)
        boxes[0]['size'][0]=50;boxes[0]['center'][0]=25
        added,stats=generate_collision(*cube(),10,existing_shapes=boxes)
        self.assertEqual(len(added),1);self.assertEqual(added[0]['center'],[75,50,50]);self.assertEqual(added[0]['size'],[50,100,100])
        repeated,_=generate_collision(*cube(),10,existing_shapes=boxes+added);self.assertEqual(repeated,[])
    def test_disabled_and_rotated_boxes(self):
        boxes,_=generate_collision(*cube(),10);boxes[0]['rotation']=[0,90,0]
        added,_=generate_collision(*cube(),10,existing_shapes=boxes);self.assertEqual(added,[])
        boxes[0]['mode']='NoCollision'
        added,_=generate_collision(*cube(),10,existing_shapes=boxes);self.assertEqual(len(added),1)
    def test_closed_cube_fills_and_merges(self):
        boxes,stats=generate_collision(*cube(),10)
        self.assertEqual(len(boxes),1);self.assertEqual(boxes[0]['center'],[50,50,50]);self.assertEqual(boxes[0]['size'],[100,100,100]);self.assertGreater(stats['interior_cells'],0)
    def test_open_box_keeps_accessible_interior(self):
        boxes,stats=generate_collision(*cube(open_top=True),10)
        self.assertEqual(stats['interior_cells'],0);self.assertFalse(contains(boxes,(55,55,55)))
    def test_disconnected_solids_do_not_bridge(self):
        boxes,_=generate_collision(*combine(cube(),cube((140,0,0),(240,100,100))),10)
        self.assertTrue(contains(boxes,(55,55,55)));self.assertFalse(contains(boxes,(125,55,55)))
    def test_concavity_stays_empty(self):
        boxes,_=generate_collision(*combine(cube((0,0,0),(200,50,50)),cube((0,50,0),(50,200,50))),10)
        self.assertFalse(contains(boxes,(105,105,25)));self.assertTrue(contains(boxes,(105,25,25)))
    def test_triangle_sat_avoids_bounding_box_fill(self):
        v=[(0,0,0),(100,0,0),(0,100,0),(0,0,100)];t=[(0,1,2),(0,3,1),(0,2,3),(1,3,2)]
        boxes,_=generate_collision(v,t,10);self.assertTrue(contains(boxes,(15,15,15)));self.assertFalse(contains(boxes,(85,85,85)))
    def test_flat_surface_gets_thickness(self):
        boxes,_=generate_collision([(0,0,0),(100,0,0),(100,100,0),(0,100,0)],[(0,1,2),(0,2,3)],10)
        self.assertEqual(len(boxes),1);self.assertEqual(boxes[0]['size'],[100,100,10])
    def test_limits_and_cancel(self):
        cancel=threading.Event();cancel.set()
        with self.assertRaises(FillCancelled):generate_collision(*cube(),10,cancel=cancel)
        with self.assertRaises(ValueError):generate_collision(*cube(),.01)
        with self.assertRaises(ValueError):generate_collision(*cube(open_top=True),10,max_boxes=1)
        for step in (0,-1,float('nan')):
            with self.assertRaises(ValueError):generate_collision(*cube(),step)

if __name__=='__main__':unittest.main(verbosity=2)
