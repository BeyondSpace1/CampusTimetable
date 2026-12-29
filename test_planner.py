import unittest
from planner import solve,validate,policy
from rules import clean,conflicts
def row(i=1,**kw):
    r=dict(id=i,group='II-A',teacher='JK',room='LAB 1',course='DS',day=0,start=1,length=2)
    return clean(dict(r,**kw))
class PlannerTests(unittest.TestCase):
    def test_global(self):
        x,n,m=solve([row()],2,'',[dict(row(group='EEE:III-A',teacher='AB'),count=1,when='Mon 1')])
        self.assertEqual(m,'Whole timetable')
        self.assertEqual(n,3)
        validate(x,policy(''))
    def test_impossible(self):
        with self.assertRaises(ValueError):solve([row()],2,'lock | 1\nfaculty | JK | Mon 1 | 1',[])
    def test_resources(self):
        x,_,_=solve([row()],2,'teachers | CSE | DS | X/Y\nrooms | CSE | DS | LAB 9',[])
        self.assertEqual((x[0]['teacher'],x[0]['room']),('X/Y','LAB 9'))
    def test_overlap(self):
        for g in ['II-A1','II-@A','CSE:II-A']:
            self.assertTrue(conflicts(row(2,group=g,teacher='A',room='LAB 8'),[row()]))
        self.assertFalse(conflicts(row(2,group='IT:II-A',teacher='A',room='LAB 8'),[row()]))
    def test_repeat(self):
        x,_,_=solve([],1,'closed | Mon 1 | 10',[dict(row(),count=3)])
        self.assertEqual(len(set(r['day'] for r in x)),3)
        self.assertTrue(all(r['day'] for r in x))
    def test_protected(self):
        with self.assertRaises(ValueError):solve([row(course='SEC test')],2,'room | LAB 1 | Mon 2 | 3',[])
    def test_cap(self):
        with self.assertRaises(ValueError):validate([row(length=9)],policy(''))
if __name__=='__main__':unittest.main()
