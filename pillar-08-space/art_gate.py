"""Production art gate: finished drawings may not be made from the layout renderer.

    python3 art_gate.py ../collab/003-shot05-still/place.py     check one drawing program
    python3 art_gate.py --test                                   prove the gate catches broken examples

The layout may give a drawing its camera and measurements. It may not give it a picture, a tone, a depth edge or a face edge.
This reads the program and the project files it imports. It cannot judge whether a drawing is good, and it is not proof against
someone hiding the call; a person still compares the still with the layout.
"""
import ast, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
CALLS = {'render', 'image', 'box', 'bone', 'poly', '_tri', 'actor', 'prop', 'lines', 'place_lines'}          # things on proxy or View that make a picture
FIELDS = {'face', 'owner', 'tone'}
FILES = ('guide.png', 'rough.mp4', 'layout.png')

def check(path, seen=None):
    path = Path(path).resolve(); seen = seen if seen is not None else set()
    if path in seen or path.name in ('proxy.py', 'space.py'): return []
    seen.add(path); tree = ast.parse(path.read_text()); bad = []; mods, views, funcs = set(), set(), set()
    say = lambda n, why: bad.append(f'{path.name}:{n.lineno} {why}')
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name == 'proxy': mods.add(a.asname or a.name)
                bad += follow(path, a.name, seen)
        if isinstance(n, ast.ImportFrom) and n.module:
            if n.module == 'proxy':
                for a in n.names:
                    if a.name == '*': say(n, 'imports everything from the layout renderer')
                    elif a.name == 'View': funcs.add(a.asname or a.name)
                    else: say(n, f'imports {a.name} from the layout renderer')
            elif n.module == 'shot_proof': say(n, 'imports the outline proof')
            else: bad += follow(path, n.module, seen)
    isview = lambda c: isinstance(c, ast.Call) and ((isinstance(c.func, ast.Name) and c.func.id in funcs) or (isinstance(c.func, ast.Attribute) and c.func.attr == 'View' and getattr(c.func.value, 'id', None) in mods))
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and isview(n.value): views |= {t.id for t in n.targets if isinstance(t, ast.Name)}
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute):
            on = getattr(n.value, 'id', None)
            if on in mods and n.attr != 'View': say(n, f'uses proxy.{n.attr}')
            if (on in views or isview(n.value)) and n.attr in CALLS | FIELDS: say(n, f'draws from the layout view ({n.attr})')
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and any(n.value.endswith(f) for f in FILES): say(n, f'opens the layout picture {n.value}')
    return bad

def follow(path, name, seen):
    for d in (path.parent, HERE, HERE.parent / 'collab' / '002-characters'):
        f = d / (name.split('.')[0] + '.py')
        if f.is_file(): return check(f, seen)
    return []

GOOD = "import proxy\nv = proxy.View(e, l, 44, 1920, 1080)\nx = v.pt(p)\n"
BROKEN = dict(outlines="import proxy\ndef place(t):\n    v = proxy.render(sc, t)\n    return v\n", alias="import proxy as geo\nq = geo.render(sc, 1)\n", named="from proxy import render\n", edges="from proxy import View\nv = View(e, l, 44)\ne = v.face[1:] != v.face[:-1]\n",
              boxes="import proxy\nv = proxy.View(e, l, 44)\nv.box(c, 'train', 90)\n", picture="import cv2\ng = cv2.imread('guide.png')\n", proof="from shot_proof import lines\n")

def test():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / 'art.py'; f.write_text(GOOD); r = [('camera only', not check(f))]
        for n, s in BROKEN.items(): f.write_text(s); r.append((n, bool(check(f))))
        (Path(d) / 'helper.py').write_text(BROKEN['outlines']); f.write_text('import helper\n'); r.append(('hidden in a helper', bool(check(f))))
    r.append(('the old shot 05 background', bool(check(HERE / 'shot_proof.py'))))
    for n, ok in r: print('ok  ' if ok else 'FAIL', n)
    return all(ok for _, ok in r)

if __name__ == '__main__':
    if sys.argv[1:] == ['--test']: sys.exit(not test())
    b = check(sys.argv[1]); print('\n'.join(b) or 'PASS: no layout picture in this drawing'); sys.exit(bool(b))
