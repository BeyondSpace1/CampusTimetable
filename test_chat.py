import unittest,base64
from test_planner import row
from chat import request
class ChatTests(unittest.TestCase):
    def ask(self,message,**kw):
        return request(dict(message=message,**kw),[row(),row(2,day=2)],3,'')
    def test_lookup(self):
        self.assertEqual(self.ask("What's in LAB 1 on Monday?")['ids'],[1])
        with self.assertRaises(ValueError):self.ask('delete DS')
    def test_edit(self):
        self.assertEqual(self.ask('Move it to Friday P2',ids=[1])[0][0]['day'],4)
        self.assertEqual(self.ask('change teacher of #1 to AB')[0][0]['teacher'],'AB')
        self.assertEqual(self.ask('swap #1 and #2')[0][0]['day'],2)
        self.assertEqual(len(self.ask('delete #1')[0]),1)
    def test_new(self):
        self.assertEqual(self.ask('Add Circuits for ECE:III-A with JK in LAB 15 on Friday P2 for 2 periods')[1],4)
    def test_import(self):
        f=dict(name='a.csv',data=base64.b64encode(b'action,id,teacher\nupdate,1,AB\ndelete,2,').decode())
        self.assertIn('AB',self.ask('show the file',file=f)['answer'])
        result=self.ask('import file',file=f)[0]
        self.assertEqual([r['teacher'] for r in result],['AB'])
