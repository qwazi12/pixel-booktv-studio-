"""A change to a module that one shot plan imports rebuilds that plan only. Run with python3 -m pbs.cache_test."""
from pathlib import Path
from pbs.episode import Episode
from pbs.shot import cache_key, ROOT


def keys():
    return {name: cache_key(Episode(ROOT/'episodes'/name, '/tmp/pbs_cache_test'), Episode(ROOT/'episodes'/name, '/tmp/pbs_cache_test').cfg)
            for name in ('first_print', 'lemon_ice', 'salt_run')}


def main():
    face = ROOT/'pbs/face.py'
    original = face.read_bytes()
    before = keys()
    try:
        face.write_bytes(original.replace(b"'o':     [('oval', 'line', (7, 37, 18, 48), 0)",
                                          b"'o':     [('oval', 'line', (8, 37, 18, 48), 0)", 1))
        assert face.read_bytes() != original, 'test edit did not apply'
        after = keys()
    finally:
        face.write_bytes(original)
    assert after['first_print'] != before['first_print'], 'a face-only edit must rebuild First Print'
    assert after['lemon_ice'] == before['lemon_ice'] and after['salt_run'] == before['salt_run'], 'unrelated plans must stay cached'
    assert keys() == before, 'restoring the module restores the keys'
    print('PASS: face-only edit rebuilds first_print', before['first_print'], '->', after['first_print'],
          '; lemon_ice and salt_run keep', before['lemon_ice'], before['salt_run'])


if __name__ == '__main__':
    main()
