"""Collaboration gateway: Claude hands Codex a written request and gets drawings, code and a lesson back.

    python3 collab/ask_codex.py 001-heads --ref portraits.png line-style.jpg     first message of a round
    python3 collab/ask_codex.py 001-heads --again FEEDBACK-1.md                  reply in the same conversation

Codex runs in its own sandbox: it can read this project but only write inside the round's folder, with no
image generation, web search, browser, screen control, apps or plugins. It never commits or pushes.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = '/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex'
OFF = ('image_generation', 'browser_use', 'browser_use_external', 'computer_use', 'in_app_browser', 'apps', 'plugins')

def main():
    a = argparse.ArgumentParser(); a.add_argument('round'); a.add_argument('--ref', nargs='*', default=[])
    a.add_argument('--again'); a.add_argument('--effort', default='high'); a.add_argument('--minutes', type=int, default=60); a = a.parse_args()
    codex = os.environ.get('CODEX_BIN') or shutil.which('codex') or APP
    if not Path(codex).exists(): sys.exit('Codex was not found. Set CODEX_BIN to its path.')
    room = (HERE / a.round).resolve()
    if room.parent != HERE or not room.is_dir(): sys.exit(f'No round folder named {a.round}')
    note = room / (a.again or 'REQUEST.md'); mark = room / 'thread.txt'
    if not note.is_file(): sys.exit(f'Missing {note.name}')
    if a.again and not mark.exists(): sys.exit('This round has not been started yet')
    if not a.again and mark.exists(): sys.exit('This round is already started; use --again')
    refs = [HERE / 'refs' / r for r in a.ref]
    for r in refs:
        if not r.is_file(): sys.exit(f'Missing reference {r.name}')
    reply = room / ('REPLY.md' if not a.again else 'REPLY-' + Path(a.again).stem + '.md')
    cmd = [codex, 'exec'] + (['resume', mark.read_text().strip()] if a.again else ['-C', str(room), '-s', 'workspace-write'])
    cmd += ['--json', '-o', str(reply), '-c', f'model_reasoning_effort="{a.effort}"', '-c', 'approval_policy="never"', '-c', 'sandbox_mode="workspace-write"', '-c', 'web_search="disabled"']
    for f in OFF: cmd += ['--disable', f]
    for r in refs: cmd += ['-i', str(r)]
    cmd += ['-']
    text = (HERE / 'RULES.md').read_text() + '\n\n---\n\n' + note.read_text()
    with open(room / 'run.jsonl', 'a') as log, open(room / 'err.txt', 'a') as err:
        p = subprocess.Popen(cmd, cwd=room, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        p.stdin.write(text); p.stdin.close()
        import threading; stop = threading.Timer(a.minutes * 60, p.terminate); stop.start()
        for line in p.stdout:
            log.write(line); log.flush()
            try: d = json.loads(line)
            except ValueError: continue
            if d.get('type') == 'thread.started': mark.write_text(d['thread_id'])
            if d.get('type') in ('error', 'turn.failed'): print('PROBLEM', json.dumps(d)[:600])
            if d.get('type') == 'turn.completed': print('used', d.get('usage'))
        code = p.wait(); stop.cancel()
    print('exit', code, '| reply', reply.name if reply.exists() else 'none'); sys.exit(code)

if __name__ == '__main__': main()
