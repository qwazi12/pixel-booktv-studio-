"""The gate must pass good plans and refuse broken ones for the right reason.   python3 test_gate.py"""
import copy, sys
from pathlib import Path
from space import Scene
import checks

HERE = Path(__file__).parent / 'scenes'

def obj(w, id): return next(o for o in w['objects'] if o['id'] == id)
def shot(s, id): return next(x for x in s['shots'] if x['id'] == id)

def far_train(w, b, s): obj(w, 'train')['at'][0] = 11.5; obj(w, 'train')['yaw'] = 180; b['motion']['train']['dir'] = [0, 0, -1]
def wrong_doors(w, b, s): obj(w, 'train')['anchors']['door'].update(at=[1.55, 1.0, 5.6], normal=[1, 0, 0])
def cross_track(w, b, s): b['actors']['eli']['path'][5:8] = [[9.9, [5.6, 46.55]], [10.8, [6.4, 47.6]]]
def flip_bench(w, b, s): obj(w, 'bench')['yaw'] = 270
def behind_wall(w, b, s): shot(s, '12')['camera']['keys'] = [dict(t=27, eye=[-3.4, 1.9, 46.2], look=[1.7, 1.1, 46.2], fov=40)]
def tiny_door(w, b, s): obj(w, 'train')['measure']['door_height'] = 1.1
def giant(w, b, s): b['actors']['eli']['height'] = 3.1
def no_grip(w, b, s): b['contacts'] = [c for c in b['contacts'] if c['id'] != 'c2']; b['contacts'][0]['t'][1] = 30
def early_release(w, b, s): b['contacts'][0]['t'][1] = 23.2
def reversed_run(w, b, s): shot(s, '03')['camera']['keys'] = [dict(t=4, eye=[8.4, 1.45, 22.2], look=[3.4, 1.0, 22.2], fov=36)]; shot(s, '03')['virtual'] = 'Camera floats over the track'; shot(s, '04')['axis'] = shot(s, '03')['axis']
def backwards_train(w, b, s): b['motion']['train']['dir'] = [0, 0, -1]
def teleport(w, b, s): b['actors']['eli']['path'][1:1] = [[1.0, [3.4, 8.4]], [1.05, [3.4, 14]]]
def gazeless(w, b, s): del b['actors']['eli']['gaze']
def unnamed_size(w, b, s): del obj(w, 'bench')['measure']['seat_height']
def through_bench(w, b, s): b['actors']['stranger']['path'] = [[17, [-.2, 45.7]], [20.4, [2.3, 45.7]]]
def sun_lost(w, b, s): shot(s, '12')['camera']['keys'] = [dict(t=27, eye=[-2, 2.15, 46.2], look=[1.7, 1.12, 46.2], fov=40)]
def through_lap(w, b, s): [k.update(dir=[-1, 0, .05], off=[-.24, .62, .25]) for k in b['props']['umbrella']['keys'][2:4]]
def no_cue(w, b, s): obj(w, 'clock')['at'][2] = 60
def frozen(w, b, s): [b['actors']['eli'].pop(k) for k in ('lean', 'nod', 'shift', 'breath')]
def tiny_hands(w, b, s): shot(s, '10')['camera']['keys'] = [dict(t=22, eye=[4.3, 1.2, 46.0], look=[1.8, 1.08, 46.2], fov=44)]
def far_handle(w, b, s): b['actors']['runner']['path'][-1] = [3.9, [.2, 2.3]]
def into_road(w, b, s): b['actors']['runner']['path'][1] = [2.2, [-1.6, -.6]]
def exit_off(w, b, s): obj(w, 'station')['anchors']['exit']['at'][2] += 5
def sideways_train(w, b, s): obj(w, 'train')['yaw'] = 90
def off_gauge(w, b, s): [p['box'].__setitem__(i, p['box'][i] + .3) for p in obj(w, 'train')['parts'] if p.get('name') == 'wheel' for i in (0, 3)]
def arm_snap(w, b, s): b['actors']['eli']['reach']['L'] = [[11.5, 0, [-.3, .1, .4]], [11.52, 1, [-.3, .1, .4]], [12.5, 1, [-.3, .1, .4]], [13.5, 0, [-.3, .1, .4]]]
def far_seat(w, b, s): b['actors']['stranger']['path'][-1] = [20.5, [2.3, 45.7]]
def early_door(w, b, s): b['states']['shop_door'] = [[0, 0], [3.4, 0], [4.4, 1]]

BROKEN = [('last_train', 'train on the far track, facing away', far_train, 'ACCESS'), ('last_train', 'doors on the wrong side', wrong_doors, 'ACCESS'), ('last_train', 'path crosses the track', cross_track, 'PATH'),
          ('last_train', 'bench turned from the rails', flip_bench, 'STORY'), ('last_train', 'camera behind the wall', behind_wall, 'CAM_PLACE'), ('last_train', 'train door 1.1 m high', tiny_door, 'SCALE'), ('last_train', 'person 3.1 m tall', giant, 'SCALE'),
          ('last_train', 'umbrella opened by someone not holding it', no_grip, 'PROP_USE'), ('last_train', 'umbrella let go too early', early_release, 'PROP_HELD'), ('last_train', 'run flips direction across a cut', reversed_run, 'AXIS'),
          ('last_train', 'train drives backwards', backwards_train, 'TRAVEL'), ('last_train', 'runner teleports', teleport, 'JUMP'), ('last_train', 'eyeline missing', gazeless, 'GAZE'), ('last_train', 'seat size missing', unnamed_size, 'SCALE'), ('last_train', 'walks through the bench', through_bench, 'SOLID'),
          ('last_train', 'sun outside the dawn shot', sun_lost, 'SKY'), ('last_train', 'umbrella through his lap', through_lap, 'PROP_CLEAR'),
          ('last_train', 'exit 5 m from its door', exit_off, 'OPENING'), ('last_train', 'train across the rails', sideways_train, 'RAILS'), ('last_train', 'wheels off the rails', off_gauge, 'RAILS'),
          ('last_train', 'arm leaps in one frame', arm_snap, 'ARM_SNAP'), ('last_train', 'sits with legs stretched out', far_seat, 'SEAT'), ('last_train', 'clock out of sight', no_cue, 'TIME_SEEN'), ('last_train', 'nothing moves while he waits', frozen, 'ALIVE'), ('last_train', 'hands too small to read', tiny_hands, 'READABLE'),
          ('shop_door', 'handle out of reach', far_handle, 'REACH_ARM'), ('shop_door', 'runs into the road', into_road, 'PATH'), ('shop_door', 'door opens before it is held', early_door, 'PROP_USE')]

def main():
    bad = 0; rows = []
    for n in ('last_train', 'shop_door'):
        R = checks.run(Scene.load(HERE / n)); ok = not R.blocked; bad += not ok; rows.append((ok, n, 'as designed', 'passes', ', '.join(R.bad()) or 'nothing blocked')); a, b = checks.run(Scene.load(HERE / n)).json(), R.json(); ok = a == b; bad += not ok; rows.append((ok, n, 'run twice', 'same report', 'same' if ok else 'different'))
    for n, name, f, want in BROKEN:
        d = Scene.load(HERE / n).data(); f(*d); R = checks.run(Scene(*d)); ok = R.blocked and want in R.bad(); bad += not ok; e = next((r['evidence'] for r in R.rows if r['id'] == want and r['status'] in ('FAIL', 'UNKNOWN')), 'not caught'); rows.append((ok, n, name, f'blocked by {want}', f"{e}  [all: {', '.join(R.bad())}]"))
    for ok, *r in rows: print('ok  ' if ok else 'BAD ', ' | '.join(r))
    print(f'{len(rows) - bad} of {len(rows)} tests ok'); sys.exit(bool(bad))

if __name__ == '__main__': main()
