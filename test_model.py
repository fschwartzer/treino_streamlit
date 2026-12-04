import unittest
from model import *

class TestModel(unittest.TestCase):
    def test_cycle(self):
        d=blank()
        for letter in ORDER:
            self.assertEqual(d['next'],letter)
            d['active']=new_workout(letter)
            for e in PLAN[letter]['exercises']:
                x=empty_item(e);x['done']=True;d['active']['items'][e['id']]=x
            d=finish(d)
            self.assertIsNone(d['active'])
        self.assertEqual(d['next'],'A');self.assertEqual(len(d['history']),5)
        self.assertEqual(validate(d),d)
    def test_partial(self):
        d=blank();d['active']=new_workout('C')
        with self.assertRaises(ValueError):finish(d)
        with self.assertRaises(ValueError):finish(d,True)
        e=PLAN['C']['exercises'][0];x=empty_item(e);x['done']=True;d['active']['items'][e['id']]=x
        self.assertEqual(validate(d),d)
        d=finish(d,True);self.assertEqual(d['next'],'D');self.assertFalse(d['history'][0]['complete'])
    def test_bad_backup(self):
        for d in [None,{},dict(version=1,next='Z',history=[])]:
            with self.assertRaises(ValueError):validate(d)
    def test_prescription_counts(self):
        self.assertEqual([len(PLAN[k]['exercises']) for k in ORDER],[7,7,7,7,8])
        self.assertEqual(len(exercises('A')),8)
    def test_previous(self):
        d=blank();d['active']=new_workout('A');e=PLAN['A']['exercises'][1];x=empty_item(e);x['done']=True;x['sets'][0]={'kg':20.0,'value':10};d['active']['items'][e['id']]=x
        d=finish(d,True);self.assertEqual(previous(d,e['id'],'A')[0],x)
        self.assertEqual(previous(d,e['id'],'D'),(None,None))
if __name__=='__main__':unittest.main()
