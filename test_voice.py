import unittest
from training import new_draft,record,undo
from voice import apply_voice,context
class VoiceTests(unittest.TestCase):
 def setUp(self):self.d=new_draft(['a','b'],'20','test',True)
 def say(self,text):return apply_voice(self.d,{**context(self.d),'text':text})[0]
 def test_sequence(self):
  self.assertTrue(self.say('Treff, bom, treff.'));self.assertEqual(self.d['logs'],{'a':'101','b':''});self.assertEqual(self.d['active'],'b')
 def test_no_crossing(self):
  self.assertTrue(self.say('treff treff'));self.assertFalse(self.say('treff bom'));self.assertEqual(self.d['logs']['a'],'11');self.assertTrue(self.say('bom'));self.assertEqual(self.d['active'],'b')
 def test_stale_and_duplicate(self):
  e={**context(self.d),'text':'treff'};self.assertTrue(apply_voice(self.d,e)[0]);self.assertFalse(apply_voice(self.d,e)[0]);undo(self.d);self.assertFalse(apply_voice(self.d,e)[0]);self.assertEqual(self.d['logs']['a'],'')
 def test_wrong_phrase(self):
  self.assertFalse(self.say('jeg tror det var treff'));self.assertFalse(self.say('treff og bom'));self.assertEqual(self.d['logs']['a'],'')
 def test_undo(self):
  self.assertTrue(self.say('treff'));self.assertTrue(self.say('angre'));self.assertEqual(self.d['logs']['a'],'');self.assertTrue(self.say('treff bom treff'));self.assertFalse(self.say('angre'));self.assertEqual(self.d['logs']['a'],'101')
 def test_end_of_test(self):
  d=new_draft(['a'],'20','test',False)
  for i in range(99):record(d,'a','1',i)
  self.assertFalse(apply_voice(d,{**context(d),'text':'treff bom'})[0]);self.assertTrue(apply_voice(d,{**context(d),'text':'bom'})[0]);self.assertEqual(len(d['logs']['a']),100)
 def test_locked(self):
  self.d['at']='saved';self.assertFalse(self.say('treff'))
if __name__=='__main__':unittest.main()
