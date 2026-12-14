import copy,math,unittest,tempfile,ctypes
from pathlib import Path
from types import SimpleNamespace
import tkinter as tk
from editor import Editor
from resize_handles import resized,geometry
from collision_core import Archive,Document

class ResizeTests(unittest.TestCase):
    def test_drag_and_export(self):
        root=tk.Tk();app=Editor(root);app.scan();root.update()
        try:
            app.delete_all();app.add('Box');app.shapes[app.active]['rotation']=[10,20,30];app.refresh_shapes();root.update();app.draw()
            before=copy.deepcopy(app.shapes);undo_count=len(app.undo_stack)
            def drag(axis,shift=False,finish=True):
                app.draw();item=app.canvas.find_withtag('resize:'+str(axis))[0];x1,y1,x2,y2=app.canvas.coords(item);x,y=(x1+x2)/2,(y1+y2)/2
                vx,vy=app.resize_handles[axis]
                app.begin_drag(SimpleNamespace(x=x,y=y));self.assertIsNotNone(app.resize_drag)
                app.orbit(SimpleNamespace(x=x+vx*10,y=y+vy*10,state=1 if shift else 0))
                if finish:app.end_drag(SimpleNamespace(x=x+vx*10,y=y+vy*10))
            drag(0)
            self.assertAlmostEqual(app.shapes[app.active]['size'][0],70)
            self.assertEqual(app.shapes[app.active]['size'][1:],[50,50])
            self.assertEqual(app.shapes[app.active]['center'],before[app.active]['center'])
            self.assertEqual(len(app.undo_stack),undo_count+1)
            app.undo();self.assertEqual(app.shapes,before);app.redo()
            drag(1,shift=True);sizes=app.shapes[app.active]['size'];self.assertAlmostEqual(sizes[0]/sizes[1],70/50)
            snapshot=copy.deepcopy(app.shapes);drag(0,finish=False);app.cancel_resize();self.assertEqual(app.shapes,snapshot)
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/'resize.pak';app.doc.export(path,app.shapes);loaded=Document(Archive(path),app.doc.key)
                result=next(s for s in loaded.shapes if s['mode']!='NoCollision')
                for a,b in zip(result['size'],sizes):self.assertAlmostEqual(a,b,places=4)
        finally:
            for job in (app.draw_job,app.detail_job):
                if job:root.after_cancel(job)
            root.destroy()
    def test_other_shapes(self):
        common=dict(center=[3,4,5],rotation=[0,30,0],size=[50]*3,scale=[1]*3)
        convex=dict(common,kind='Convex',vertices=[[x,y,z] for x in [10,30] for y in [20,40] for z in [0,20]])
        grown=resized(convex,0,10)
        self.assertEqual(grown['scale'],[2,1,1])
        for a,b in zip(geometry(convex)[0],geometry(grown)[0]):self.assertAlmostEqual(a,b)
        sphere=dict(common,kind='Sphere',Radius=10)
        self.assertEqual(resized(sphere,1,5)['Radius'],15)
        capsule=dict(common,kind='Capsule',Radius=10,Length=30)
        self.assertEqual(resized(capsule,2,5)['Length'],40)
        self.assertEqual(resized(capsule,0,5)['Radius'],15)
        self.assertGreater(resized(capsule,2,-10000)['Length'],0)

if __name__=='__main__':unittest.main()
