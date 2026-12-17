import json,soundfile as sf
from pathlib import Path
C=dict(clerk=dict(skin='skin_5',hair='hair_black',hair_style='long',top='robe_blue',top_kind='tunic',bottom='denim',belt='gold',shoes='jacket_leather'),traveller=dict(skin='skin_3',hair='hair_black',hair_style='hood',top='gold',top_kind='tunic',bottom='coat_tan',belt='wood',shoes='jacket_leather'))
show=dict(palette='candidate',cast=C,name='Trantor freight terminal')
Path('shows/freight/show.json').write_text(json.dumps(show,indent=2))
lines=Path('episodes/delivery/narration.txt').read_text().splitlines()
dur=[sf.info(f'build/delivery/{i}.wav').duration for i in range(12)]
gap=(120-sum(dur)-.4)/12
plan=[
'port Establish the capital through arriving traffic|walk Introduce the night clerk crossing the dock|clerk Register the missed arrival',
'loaded Follow the grain freighter|weigh Link her hand to the scale|dial Show the needle settle on a full load',
'clerk Recall her father|loaded Hear the twin horn|ripple Show hull vibration in water',
'still Let the glass stay quiet|empty Reveal the empty platform|dash Record the first absence',
'ledger Accumulate the missing cargo|listen Turn to the ministry broadcast|radio Contradict the empty book',
'space Put the forecast on a galactic scale|clerk Connect the forecast to her work|ledger Show what she knows',
'arrive The traveller enters the frame|pair Bring the two women together|crate Show her only luggage',
'pump Reveal the brass mechanism|pipes Connect the pump to the city|city Show the inhabited levels',
'ask Have the clerk point at the pump|guest Hold for the response|plan Reveal the repair drawing',
'pair Explain the mission|space Follow the route out of the capital|guest Turn the question back on the clerk',
'ask Ask how a load can be recognized|draw Trace the shape of the vibration|ripple Match the waveform to water',
'depart Send the knowledge away|page Leave her drawing on the page|end Resolve the two notes']
shots=[];cues={}
for i,seq in enumerate(plan):
 for j,phrase in enumerate(seq.split('|')):
  kind,purpose=phrase.split(' ',1);sid=f's{len(shots)+1:02}'
  cues[sid]=dict(at=f'{i}.start',offset=round((dur[i]+gap)*j/3-.4,4))
  if shots:shots[-1]['end']='cue:'+sid
  shots.append(dict(id=sid,start='cue:'+sid if i+j else 0,end='total',purpose=purpose,serves=str(i),mood='day' if kind in 'walk clerk weigh listen arrive pair ask guest crate'.split() else ('fire' if kind in 'ledger dash page draw radio pump'.split() else 'night'),args=['dur'],params=dict(set=kind)))
cfg=dict(title='The Last Delivery • an original Foundation story',show='shows/freight',lead_in=.4,tail=gap,voice=dict(voice='af_heart',speed=1.01,engine='kokoro'),lines=[dict(id=str(i),text=t,gap_after=gap,facts=['original']) for i,t in enumerate(lines)],cues=cues,shots=shots,sources={'original':'Fictional dockside story set against the premise of Isaac Asimov’s Foundation. The clerk, passenger and pump are invented.'})
Path('episodes/delivery/episode.json').write_text(json.dumps(cfg,indent=2))
