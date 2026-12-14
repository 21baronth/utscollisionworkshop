import copy,json,tempfile,unittest
from pathlib import Path
import tkinter as tk
from editor import Editor
from collision_core import Document,Archive,merge_all_collisions
from part_state import protect_locked
from collision_simplify import simplify
from convex_merge import performance_merge

class LockingTests(unittest.TestCase):
    def test_locked_editing_naming_export(self):
        root=tk.Tk();e=Editor(root);e.scan();root.update()
        try:
            e.delete_all();e.add('Box');index=e.active;e.toggle_lock();root.update();e.draw()
            locked=copy.deepcopy(e.shapes[index]);self.assertTrue(locked['locked']);self.assertEqual(locked['mode'],'QueryAndPhysics')
            self.assertFalse(e.canvas.find_withtag('shape:'+str(index)));self.assertFalse(e.resize_handles)
            preview=e.canvas.find_withtag('locked-preview:'+str(index));self.assertTrue(preview)
            self.assertEqual(e.canvas.itemcget(preview[0],'fill'),'')
            self.assertNotEqual(e.part_at(*e.project(locked['center'])),index)
            self.assertIn('locked / hidden',e.shape_list.item(str(index),'text'))
            e.nudge('Up');e.fields['cx'].set('999');e.apply();e.remove();self.assertEqual(e.shapes[index],locked)
            e.duplicate();self.assertEqual(e.shapes[-1]['label'],'Box 2');self.assertFalse(e.shapes[-1].get('locked'))
            root.update();e.draw();self.assertFalse(e.canvas.find_withtag('locked-preview:'+str(index)))
            copied=e.active;e.shape_list.selection_set(str(index));e.pick_shape();root.update();e.draw()
            self.assertTrue(e.canvas.find_withtag('locked-preview:'+str(index)));self.assertFalse(e.resize_handles)
            self.assertEqual(e.shapes[index],locked)
            e.shape_list.selection_set(str(copied));e.pick_shape();root.update()
            e.copy_part();e.paste_part([0,0,0]);self.assertEqual(e.shapes[-1]['label'],'Box 3')
            self.assertNotIn('copy',e.shapes[-1]['label'])
            self.assertTrue(json.loads(json.dumps(e.shapes))[index]['locked'])
            e.delete_all();self.assertEqual([s for s in e.shapes if s.get('locked')],[locked]);self.assertEqual(sum(s['mode']!='NoCollision' for s in e.shapes),1)
            e.active=next(i for i,s in enumerate(e.shapes) if s.get('locked'));e.refresh_shapes()
            with tempfile.TemporaryDirectory() as folder:
                p=Path(folder)/'locked.pak';e.doc.export(p,e.shapes);d=Document(Archive(p),e.doc.key)
                self.assertEqual(sum(s['mode']!='NoCollision' for s in d.shapes),1)
            e.toggle_lock();root.update();e.draw();self.assertFalse(e.shapes[e.active]['locked']);self.assertTrue(e.canvas.find_withtag('shape:'+str(e.active)))
            e.undo();self.assertTrue(any(s.get('locked') for s in e.shapes))
        finally:
            for job in (e.draw_job,e.detail_job):
                if job:root.after_cancel(job)
            root.destroy()
    def test_bulk_preserves_locks(self):
        from test_collision_union import box
        locked=box((200,0,0),(50,50,50));locked['locked']=True
        shapes=[locked,box((0,0,0),(50,50,50)),box((10,0,0),(50,50,50))]
        for operation,args in [(simplify,(1,)),(performance_merge,(0,0)),(merge_all_collisions,())]:
            result,_=protect_locked(operation,shapes,*args)
            self.assertEqual(next(s for s in result if s.get('locked')),locked)
            self.assertEqual(sum(s['mode']!='NoCollision' for s in result),2)
        self.assertEqual(shapes[0],locked)

if __name__=='__main__':unittest.main()
