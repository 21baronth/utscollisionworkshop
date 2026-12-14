import copy,math,tempfile,unittest
from pathlib import Path
from app_paths import game_root
from types import SimpleNamespace
from unittest.mock import patch
import tkinter as tk
from editor import Editor
from collision_core import Document,Archive,shape_points

class ContextEditing(unittest.TestCase):
    def test_context_workflow(self):
        root=tk.Tk();app=Editor(root);app.scan();root.update()
        try:
            app.delete_all();root.update()
            def event(x,y):return SimpleNamespace(x=x,y=y,x_root=root.winfo_rootx()+x,y_root=root.winfo_rooty()+y)
            def menu(x,y):
                e=event(x,y)
                with patch.object(tk.Menu,'tk_popup'):
                    app.begin_pan(e);app.end_pan(e)
                return app.context_menu
            for yaw,pitch in [(0,0),(-math.pi/2,0),(0,math.pi/2),(.4,.7)]:
                app.view(yaw,pitch);app.pan=[15,-20];root.update()
                pos=app.cursor_position(170,230)
                for a,b in zip(app.project(pos),(170,230)):self.assertAlmostEqual(a,b)
            view=copy.deepcopy((app.origin,app.pan,app.yaw,app.pitch,app.zoom))
            m=menu(170,230);self.assertEqual(m.entrycget(5,'state'),'disabled')
            m.invoke(0);root.update()
            for a,b in zip(app.project(app.shapes[app.active]['center']),(170,230)):self.assertAlmostEqual(a,b)
            self.assertEqual(view,(app.origin,app.pan,app.yaw,app.pitch,app.zoom))
            app.shapes[app.active]['size']=[70,80,90];app.refresh_shapes()
            menu(170,230).invoke(4);root.update()
            menu(310,280).invoke(5);root.update()
            self.assertEqual(app.shapes[app.active]['size'],[70,80,90])
            for a,b in zip(app.project(app.shapes[app.active]['center']),(310,280)):self.assertAlmostEqual(a,b)
            previous=len(app.shapes);app.undo();self.assertEqual(len(app.shapes),previous-1);app.redo()
            # Drag away and back must never open a menu.
            with patch.object(app,'open_context_menu') as popup:
                app.begin_pan(event(100,100));app.pan_drag(event(120,100));app.pan_drag(event(100,100));app.end_pan(event(100,100));popup.assert_not_called()
            # Copy an original hull, including an off-origin vertex cloud.
            arc=Archive(next((game_root() / 'UnderTheSandREDUX/Content/Paks').glob('*WindowsNoEditor.pak')))
            doc=Document(arc,next(k for k in arc.meshes() if k.endswith('SM_Car_Bear_Body')))
            app.shape_clipboard=copy.deepcopy(next(s for s in doc.shapes if s['kind']=='Convex'))
            destination=app.cursor_position(220,180);app.paste_part(destination);root.update()
            points=shape_points(app.shapes[app.active]);mid=[(min(p[i] for p in points)+max(p[i] for p in points))/2 for i in range(3)]
            for a,b in zip(app.project(mid),(220,180)):self.assertAlmostEqual(a,b)
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'context.pak';app.doc.export(p,app.shapes);loaded=Document(Archive(p),app.doc.key)
                self.assertEqual(len(loaded.shapes),len(app.shapes))
        finally:
            for job in (app.draw_job,app.detail_job):
                if job:root.after_cancel(job)
            root.destroy()

if __name__=='__main__':unittest.main()
