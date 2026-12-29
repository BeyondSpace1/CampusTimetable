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

class ClashRegression(unittest.TestCase):
    def test_batch(self):
        a=row(group='IV-A1')
        b=row(2,group='IV-A1',teacher='BB',room='LAB 7')
        self.assertTrue(conflicts(a,[b]))
        self.assertFalse(conflicts(a,[dict(b,group='IV-A2')]))
    def test_second_period(self):
        a=row(teacher='XY/JK')
        b=row(2,group='IV-A',room='LAB 7',teacher='jk',start=2)
        self.assertIn('Faculty',conflicts(a,[b])[0])
        self.assertFalse(conflicts(a,[dict(b,start=3)]))
    def test_no_self_clash(self):
        self.assertFalse(conflicts(row(),[row()]))
    def test_daily_limit(self):
        from planner import manual_issues
        occupied=row(2,group='IV-A',room='LAB 7',length=8)
        self.assertIn('Faculty JK',manual_issues(row(start=9),[occupied],policy(''))[0])
if __name__=='__main__':unittest.main()
