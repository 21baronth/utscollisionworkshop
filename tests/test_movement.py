"""Exercise Tk key dispatch, focus, controls and undo, not just nudge()."""
import tkinter as tk
import unittest
from editor import Editor

class MovementEvents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=tk.Tk();cls.app=Editor(cls.root);cls.app.scan()
        cls.root.update();cls.root.focus_force();cls.root.update()
    @classmethod
    def tearDownClass(cls):
        for job in (cls.app.draw_job,cls.app.detail_job):
            if job:cls.root.after_cancel(job)
        cls.root.destroy()
    def setUp(self):
        self.e=self.app;self.e.active=2;self.e.refresh_shapes();self.root.update()
    def key(self,widget,key,state=0):
        widget.focus_set();self.root.update()
        self.assertIs(self.root.focus_get(),widget)
        widget.event_generate('<KeyPress>',keysym=key,state=state);self.root.update()
    def test_arrows_keep_selected_row(self):
        for widget in (self.e.shape_list,self.e.canvas,self.e.move_buttons['Up']):
            before=list(self.e.shapes[2]['center'])
            self.key(widget,'Up')
            self.assertEqual(self.e.active,2);self.assertAlmostEqual(self.e.shapes[2]['center'][0],before[0]+1)
    def test_fine_keypad_and_platform_state(self):
        for key,state,delta in [('Up',1,.1),('Up',0x20000,1),('Up',0x8,1)]:
            before=self.e.shapes[2]['center'][0];self.key(self.e.canvas,key,state)
            self.assertAlmostEqual(self.e.shapes[2]['center'][0],before+delta)
        # Windows Tk reports keypad navigation as plain arrows and cannot
        # synthesize KP_Up; verify the alternate-platform alias separately.
        from types import SimpleNamespace
        before=self.e.shapes[2]['center'][0]
        self.e.nudge_key(SimpleNamespace(widget=self.e.canvas,keysym='KP_Up',state=0))
        self.assertAlmostEqual(self.e.shapes[2]['center'][0],before+1)
    def test_text_entry_does_not_move(self):
        before=list(self.e.shapes[2]['center']);self.key(self.e.entries['cx'],'Up')
        self.assertEqual(before,self.e.shapes[2]['center'])
    def test_move_button_focus_and_undo(self):
        before=list(self.e.shapes[2]['center']);self.e.move_buttons['Right'].invoke();self.root.update()
        self.assertIs(self.root.focus_get(),self.e.canvas)
        self.assertAlmostEqual(self.e.shapes[2]['center'][1],before[1]+1)
        self.e.undo();self.assertEqual(before,self.e.shapes[2]['center'])
    def test_apply_returns_keyboard_focus(self):
        self.e.entries['cx'].focus_set();self.e.apply_and_focus();self.root.update()
        self.assertIs(self.root.focus_get(),self.e.canvas)

if __name__=='__main__':unittest.main(verbosity=2)
