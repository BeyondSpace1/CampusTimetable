from unittest import TestCase
from unittest.mock import patch
from chat import request
from rules import records
import timetable_nlp as lm
class LocalModel(TestCase):
 def ask(self,text):
  with patch.object(lm,'predict',wraps=lm.predict) as decoder:
   reply=request({'message':text},records,1+len(records),'')
   self.assertTrue(decoder.called)
   self.assertNotIn('changes',reply)
   return reply
 def test_free(self):
  self.assertIn('Empty periods',self.ask('When could I use Lab 06?')['answer'])
 def test_directions(self):
  for text,start in [('Which lab is the busiest?','Highest'),('Which lab has the lowest utilisation?','Lowest')]:
   result=self.ask(text)['answer']
   self.assertTrue(result.startswith(start))
   numbers=[int(x.split(' · ')[1].split('/')[0]) for x in result.splitlines()[1:]]
   self.assertEqual(numbers,sorted(numbers,reverse=start=='Highest'))
 def test_teacher(self):
  row=next(r for r in records if r['teacher']!='-')
  self.assertIn(row['teacher'].split('/')[0],self.ask('Who handles '+row['course']+'?')['answer'])
 def test_no_write(self):
  with patch.object(lm,'predict',side_effect=AssertionError('Model invoked for a change')):
   with self.assertRaises(ValueError):request({'message':'delete #999999'},records,1+len(records),'')
 def test_reverse_guard(self):
  with patch.object(lm,'predict',return_value=('high',.99)):
   self.assertIn('clarify',self.ask('Which lab has the lowest utilisation?')['answer'])
