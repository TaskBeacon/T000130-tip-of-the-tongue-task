import unittest
from pathlib import Path
from types import SimpleNamespace
import random
import yaml
from src.utils import text_attempt,score_trial,summarize,prepare_protocol,response_stamp
ITEM=dict(accepted=['日晷'],initial_sound='r',character_count=2)
class Scoring(unittest.TestCase):
 def test_no_submit_not_resolution(self):
  a=text_attempt('日晷',False,None,ITEM['accepted'])
  r=score_trial('tot',None,a,'3',None,None,ITEM,1.0)
  self.assertFalse(r['confirmed_tot']);self.assertFalse(r['spontaneous_resolved'])
 def test_initial_inventory(self):
  for value,expected in [('r',True),('sh',False),('y',None),('',None),('0',False)]:
   a=text_attempt(value,True,.1,[])
   r=score_trial('tot',None,None,'1',a,'0',ITEM,None)
   self.assertEqual(r['initial_sound_correct'],expected);self.assertIsNone(r['character_count_correct'])
 def test_recognition_only_not_typed(self):
  r=score_trial('tot',None,None,'1',None,None,ITEM,None)
  self.assertEqual(r['confirmation_basis'],'recognition');self.assertFalse(r['typed_confirmed'])
  self.assertEqual(summarize([r])['recognition_only_confirmed_n'],1)
 def test_traditional_and_punctuation(self):
  self.assertTrue(text_attempt(' 繅絲。',True,.3,['缫丝','繅絲'])['correct'])
 def test_missing_not_unknown(self):
  r=score_trial('missing',None,None,None,None,None,ITEM,None)
  self.assertEqual(summarize([r])['judgment_missing_n'],1)


class Protocol(unittest.TestCase):
    def load(self, name='config'):
        path = Path(__file__).resolve().parents[1] / 'config' / f'{name}.yaml'
        raw = yaml.safe_load(path.read_text(encoding='utf8'))
        return SimpleNamespace(**raw['task'], trials_per_block=raw['task']['trial_per_block']), raw

    def test_production_seed_and_unique_items(self):
        settings, raw = self.load()
        prepare_protocol(settings, raw, 'human')
        self.assertEqual(settings.block_seed, [130031])
        self.assertFalse(settings.synthetic_fixture)
        settings.conditions[0] = settings.conditions[-1]
        with self.assertRaisesRegex(ValueError, 'distinct'):
            prepare_protocol(settings, raw, 'human')

    def test_reject_prefilled_and_validation_profiles(self):
        for name in ('config_qa','config_scripted_sim','config_sampler_sim'):
            settings, raw = self.load(name)
            with self.assertRaisesRegex(ValueError,'research'):
                prepare_protocol(settings, raw, 'human')
            prepare_protocol(settings, raw, 'qa' if name=='config_qa' else 'sim')
            self.assertTrue(settings.synthetic_fixture)
        settings, raw = self.load()
        settings.synthetic_text={'tot01':{'known_answer':'日晷'}}
        with self.assertRaisesRegex(ValueError,'research'):
            prepare_protocol(settings, raw, 'human')
        settings, raw = self.load()
        raw['stimuli']['editor']['text']='日晷'
        with self.assertRaisesRegex(ValueError,'research'):
            prepare_protocol(settings, raw, 'human')

    def test_sampler_exercises_partial_and_early_paths(self):
        from responders.task_sampler import TaskSamplerResponder
        sampler=TaskSamplerResponder()
        sampler.start_session(None,random.Random(1))
        def key(item,phase,keys):
            return sampler.act(SimpleNamespace(condition_id=item,phase=phase,valid_keys=keys)).key
        self.assertEqual([key('tot0'+str(i),'judgment',['1','2','3']) for i in range(1,5)],['2','2','3','1'])
        self.assertEqual(key('tot02','initial_sound',['f2','f4']),'f4')
        item=self.load('config_sampler_sim')[0].items['tot02']
        draft=text_attempt('s',False,.1,[])
        answer=text_attempt(item['target'],True,.12,item['accepted'])
        row=score_trial('tot',None,answer,'1',draft,None,item,.15)
        self.assertEqual(row['resolution_latency_s'],.15)
        self.assertEqual(summarize([row])['initial_sound_denominator'],0)

    def test_missing_or_backward_clock_retains_resolution_without_timing(self):
        for rt in [None, -1, float('inf'), float('nan')]:
            self.assertIsNone(response_stamp(SimpleNamespace(get_state={'rt':rt,'flip_time':5}.get)))
        answer=text_attempt('日晷',True,.12,ITEM['accepted'])
        for latency in [None, -1, float('nan')]:
            row=score_trial('tot',None,answer,'1',None,None,ITEM,latency)
            self.assertTrue(row['typed_confirmed'])
            self.assertIsNone(row['resolution_latency_s'])
            self.assertIsNone(summarize([row])['resolution_latency_mean_s'])

if __name__=='__main__':unittest.main()
