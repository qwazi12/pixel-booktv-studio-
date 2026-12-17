# An episode is a folder: episode.json (lines, voice, cues, shot list), shots.py (shot functions), sound.py (score), assets/.
import json, importlib.util, sys
from pathlib import Path

class Episode:
    def __init__(self, folder, build=None):
        self.dir = Path(folder).resolve()
        self.cfg = json.loads((self.dir / 'episode.json').read_text())
        self.build = Path(build or (Path('build') / self.dir.name)).resolve()
        self.build.mkdir(parents=True, exist_ok=True)

    def module(self, name):
        key = f'pbs_ep_{self.dir.name}_{name}'
        if key in sys.modules: return sys.modules[key]
        spec = importlib.util.spec_from_file_location(key, self.dir / f'{name}.py')
        mod = importlib.util.module_from_spec(spec); sys.modules[key] = mod; spec.loader.exec_module(mod)
        return mod

    def schedule(self): return json.loads((self.build / 'schedule.json').read_text())
    def cues(self): return json.loads((self.build / 'cues.json').read_text())

    def resolve_time(self, v, cues):
        if isinstance(v, (int, float)): return float(v)
        if v == 'total': return cues['total']
        if v.startswith('cue:'): return cues[v[4:]]
        raise ValueError(f'unknown time {v!r}')

    def shot_table(self):
        """[(start, end, function, extra_args, mood)] in time order, from the shot list in episode.json."""
        cues = self.cues(); shots = self.module('shots'); out = []
        for s in self.cfg['shots']:
            a, b = self.resolve_time(s['start'], cues), self.resolve_time(s['end'], cues)
            args = []
            for arg in s.get('args', []):
                if arg == 'dur': args.append(b - a)
                elif arg.startswith('rel:'): args.append([c - a for c in cues[arg[4:]]])
                else: raise ValueError(f'unknown shot arg {arg!r}')
            out.append((a, b, getattr(shots, s['id']), args, s.get('mood', 'day')))
        return out

    def apply_cast(self):
        """Hand the episode's cast (which materials each character wears) to the character library."""
        from pbs.library import scene
        scene.state['cast'] = self.cfg.get('cast', {})
