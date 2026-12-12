from dataclasses import dataclass
from psyflow.sim.contracts import Action

@dataclass
class TaskSamplerResponder:
    rt_s: float=.15
    def start_session(self,session,rng): self.rng=rng
    def act(self,obs):
        keys=list(obs.valid_keys or [])
        if not keys:
            return Action(key=None,rt_s=None)
        selections = {
            'tot01': {'judgment':'2', 'character_count':'2'},
            'tot02': {'judgment':'2', 'initial_sound':'f4'},
            'tot03': {'judgment':'3', 'verification':'3'},
            'tot04': {'judgment':'1', 'verification':'2'},
        }
        key = selections.get(obs.condition_id, {}).get(obs.phase, keys[0])
        return Action(key=key,rt_s=self.rt_s*(.8+.4*self.rng.random()))
    def on_feedback(self,feedback): pass
    def end_session(self): pass
