import copy,math,tempfile,unittest
from pathlib import Path
import tkinter as tk
from editor import Editor
from collision_core import Archive,Document

class DragMoveTests(unittest.TestCase):
    def test_drag_workflow(self):
        root=tk.Tk();app=Editor(root);app.scan();root.update()
        try:
            app.delete_all();app.add('Box');idx=app.active
            app.shapes[idx]['center']=[0,0,0];app.origin=[0,0,0];app.pan=[0,0];app.zoom=2;app.view(0,0);app.refresh_shapes();root.update()
            def event(kind,x,y,state=0):
                app.canvas.event_generate(kind,x=round(x),y=round(y),state=state);root.update()
            def start():
                app.draw();x,y=app.project(app.shapes[idx]['center']);event('<ButtonPress-1>',x,y);self.assertIsNotNone(app.move_drag);return x,y
            camera=copy.deepcopy((app.origin,app.pan,app.yaw,app.pitch,app.zoom));before=copy.deepcopy(app.shapes);count=len(app.undo_stack)
            x,y=start();event('<B1-Motion>',x+40,y+20,256);event('<ButtonRelease-1>',x+40,y+20)
            self.assertEqual(app.shapes[idx]['center'],[0,20,-10]);self.assertEqual(camera,(app.origin,app.pan,app.yaw,app.pitch,app.zoom));self.assertEqual(len(app.undo_stack),count+1)
            app.undo();self.assertEqual(app.shapes,before);app.redo();self.assertEqual(app.shapes[idx]['center'],[0,20,-10])
            app.active=idx;app.view(0,math.pi/2);app.refresh_shapes();root.update();base=list(app.shapes[idx]['center'])
            x,y=start();event('<B1-Motion>',x+60,y+20,257);self.assertEqual(app.move_drag['axis'],1)
            event('<B1-Motion>',x+40,y+100,257);self.assertEqual(app.move_drag['axis'],1)
            event('<ButtonRelease-1>',x+40,y+100)
            for k in (0,2):self.assertAlmostEqual(app.shapes[idx]['center'][k],base[k])
            self.assertAlmostEqual(app.shapes[idx]['center'][1],base[1]+20)
            before=copy.deepcopy(app.shapes);count=len(app.undo_stack);x,y=start();event('<B1-Motion>',x+30,y+30,256);app.cancel_resize();root.update()
            self.assertEqual(app.shapes,before);self.assertEqual(len(app.undo_stack),count)
            # A click selects/focuses without recording an edit.
            x,y=start();event('<ButtonRelease-1>',x,y);self.assertEqual(len(app.undo_stack),count)
            # Empty space keeps orbit behavior.
            yaw=app.yaw;app.draw();self.assertIsNone(app.part_at(10,100));event('<ButtonPress-1>',10,100);event('<B1-Motion>',25,110,256);event('<ButtonRelease-1>',25,110);self.assertNotEqual(app.yaw,yaw)
            with tempfile.TemporaryDirectory() as temp:
                path=Path(temp)/'drag.pak';app.doc.export(path,app.shapes);loaded=Document(Archive(path),app.doc.key)
                moved=next(s for s in loaded.shapes if s['mode']!='NoCollision')
                for a,b in zip(moved['center'],app.shapes[idx]['center']):self.assertAlmostEqual(a,b,places=4)
        finally:
            for job in (app.draw_job,app.detail_job):
                if job:root.after_cancel(job)
            root.destroy()

if __name__=='__main__':unittest.main()
