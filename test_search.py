import unittest
from rules import records
from chat import request
class Search(unittest.TestCase):
 def ask(self,msg,rows=records,**kw):
  return request(dict(message=msg,**kw),rows,1+max(r['id'] for r in rows),'')
 def test_variants(self):
  canonical=self.ask('Show LAB 6')
  self.assertTrue(canonical['ids'])
  for text in ['Shou lab 6','SHow Lab 06','Show LAB 06','lab-006','Show lab6','Show computer lab 06','show me the timetable for lab six','What is the utilization of Lab 06?']:
   self.assertEqual(self.ask(text),canonical)
 def test_followup(self):
  self.assertEqual(self.ask('What about Friday?',room='LAB 6'),self.ask('Show Lab 06 on Friday'))
 def test_exact(self):
  self.assertFalse(self.ask('Show LAB 0600')['ids'])
 def test_typo_write(self):
  with self.assertRaises(ValueError):self.ask('Delet #1')
 def test_new_room(self):
  a=self.ask('Show lab-0099',[dict(records[0],room='LAB 99')])
  self.assertEqual(a['ids'],[records[0]['id']])
 def test_free(self):
  self.assertEqual(self.ask('When is it free?',room='LAB 6')['ids'],[])
