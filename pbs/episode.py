# An episode is a folder: episode.json (lines, voice, cues, shot list), shots.py (shot functions), sound.py (score), assets/.
import json, importlib.util, sys, os
from pathlib import Path

class Episode:
    def __init__(self, folder, build=None):
        self.dir = Path(folder).resolve()
        self.cfg = json.loads((self.dir / 'episode.json').read_text())
        self.build = Path(build or (Path('build') / self.dir.name)).resolve()
        self.build.mkdir(parents=True, exist_ok=True)
        self.show = None
        if self.cfg.get('show'):   # a show pack: cast, sets, moods and music shared by every episode of that show
            sp = Path(self.cfg['show'])
            sp = sp if sp.is_absolute() else (Path.cwd() / sp)
            if not sp.exists(): sp = self.dir / self.cfg['show']
            self.show = json.loads((sp / 'show.json').read_text())
            self.cfg.setdefault('cast', self.show.get('cast', {}))
        self.palette = os.environ.get('PBS_PALETTE') or self.cfg.get('palette') or (self.show or {}).get('palette', 'live')
        self.materials = (self.show or {}).get('materials', self.cfg.get('materials'))
        cast = self.cfg.get('cast', {})
        for who, overrides in self.cfg.get('recast', {}).get(self.palette, {}).items():
            cast[who].update(overrides)
        self.activate_palette()

    def activate_palette(self):
        from pbs.engine import palette as PAL
        PAL.use_palette(self.palette, self.materials)

    def templated(self): return all('template' in s for s in self.cfg['shots'])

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
        cues = self.cues(); out = []
        shots = None if self.templated() else self.module('shots')
        from pbs import templates
        for s in self.cfg['shots']:
            a, b = self.resolve_time(s['start'], cues), self.resolve_time(s['end'], cues)
            if 'template' in s:
                out.append((a, b, templates.make(s, self.show), [b - a], s.get('mood', 'day'))); continue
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

    def characters_used(self):
        """Every cast name a templated shot list puts on screen."""
        names = set()
        def walk(v):
            if isinstance(v, dict):
                for k, x in v.items():
                    if k in ('who', 'a', 'b') and isinstance(x, str): names.add(x)
                    else: walk(x)
            elif isinstance(v, list):
                for x in v: walk(x)
        for s in self.cfg['shots']: walk(s.get('params', {}))
        return names
