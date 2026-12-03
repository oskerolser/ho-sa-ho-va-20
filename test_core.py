import unittest,tempfile,os
from rating import *
from storage import *
from training import new_draft,record,undo
class CoreTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.db=Store(local=os.path.join(self.tmp.name,'test.sqlite3'));self.a=self.db.add_player('Oskar');self.b=self.db.add_player('Kamerat')
 def tearDown(self):self.tmp.cleanup()
 def row(self,p,s,mode='free',i=1,target='20',group='g'):
  return dict(id=uid(),player_id=p['id'],throws=s,mode=mode,target=target,at=f'2026-12-{i:02}T12:00:00+00:00',group_id=group)
 def test_names(self):self.assertEqual(self.a['id'],self.db.add_player('  OSKAR  ')['id'])
 def test_group_retry(self):
  batch=[self.row(self.a,'1110'),self.row(self.b,'0011')];self.db.save(batch);self.db.save(batch);rows=self.db.sessions();self.assertEqual(len(rows),2);self.assertEqual({r['player_id']:r['throws'] for r in rows},{self.a['id']:'1110',self.b['id']:'0011'})
 def test_atomic_failure(self):
  a=self.row(self.a,'111');b=self.row(self.b,'1','test');
  with self.assertRaises(ValueError):self.db.save([a,b])
  self.assertEqual(self.db.sessions(),[])
 def test_collision(self):
  a=self.row(self.a,'111');self.db.save([a]);b=self.row(self.b,'101');a2={**a,'throws':'000'}
  with self.assertRaises(ValueError):self.db.save([b,a2])
  self.assertEqual(self.db.sessions(),[a])
 def test_rating(self):
  rows=[self.row(self.a,'1'*h+'0'*(100-h),'test',i+1) for i,h in enumerate([42,48,45,52,55,60,58,62])];rows.append(self.row(self.a,'1'*1000,i=10));s=stats(rows);self.assertEqual(s['base'],450);self.assertEqual(s['rating'],574);self.assertEqual(s['delta'],124);self.assertEqual(s['tests'],8);self.assertEqual(s['best'],1000);self.assertAlmostEqual(s['latest_z'],handicap(270,500,62));self.assertEqual(rank(900),7);self.assertEqual(rank(1000),7)
 def test_wilson(self):
  lo,hi=wilson(135,300);self.assertTrue(394<lo<396 and 506<hi<507);self.assertEqual(longest('110111011'),3);self.assertEqual(current('110111011'),2)
 def test_turns_and_undo(self):
  d=new_draft(['a','b'],'20','test',True)
  for i,x in enumerate('110'):self.assertTrue(record(d,'a',x,i))
  self.assertEqual(d['active'],'b');self.assertFalse(record(d,'a','1',3));self.assertTrue(record(d,'b','1',0));self.assertFalse(record(d,'b','1',0));self.assertTrue(undo(d));self.assertEqual(d['logs'],{'a':'110','b':''});self.assertTrue(undo(d));self.assertEqual(d['active'],'a');self.assertEqual(d['turn_count'],2);self.assertEqual(d['logs']['a'],'11')
 def test_full_group(self):
  d=new_draft(['a','b','c'],'20','test',True)
  for i in range(300):
   p=d['active'];self.assertTrue(record(d,p,'1' if p=='b' else '0',len(d['logs'][p])))
  self.assertEqual({p:len(s) for p,s in d['logs'].items()},{'a':100,'b':100,'c':100});self.assertEqual(d['logs']['b'],'1'*100);self.assertFalse(record(d,d['active'],'1',100))
 def test_goals(self):
  self.db.add_goal(self.a['id'],'20','streak',20,'all');g=self.db.goals(self.a['id'])[0];self.assertEqual(self.db.goals(self.b['id']),[]);self.db.archive(self.b['id'],g['id']);self.assertEqual(len(self.db.goals(self.a['id'])),1);self.db.archive(self.a['id'],g['id']);self.assertEqual(self.db.goals(self.a['id']),[])
if __name__=='__main__':unittest.main()
