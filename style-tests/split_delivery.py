from zipfile import ZipFile,ZIP_DEFLATED
with ZipFile('out/Latch-extras.zip') as src:
 for group in ('stems','alternates'):
  with ZipFile('out/'+group+'.zip','w',compression=ZIP_DEFLATED,compresslevel=3) as dst:
   for file in src.namelist():
    if file.endswith('.wav')==(group=='stems') or file=='OPEN-FIRST.txt':dst.writestr(file,src.read(file))
   dst.write('logs/sync.tsv');dst.write('logs/decoded.tsv')
  with ZipFile('out/'+group+'.zip') as dst:assert dst.testzip() is None
