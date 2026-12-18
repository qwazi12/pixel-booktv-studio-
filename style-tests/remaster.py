from render import *
for arg in sys.argv[1:]:
 f=Path(arg);s=json.loads(f.read_text());p=Path('out')/f.stem
 result=json.loads((p/'metrics.json').read_text())
 for k,v in design(s,p):result[k]=mux(p,k,v)
 (p/'metrics.json').write_text(json.dumps(result,indent=2))
 print(f.stem,result['film'],result['narrated'],result['retimed'],flush=True)
