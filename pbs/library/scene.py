# Per-frame scene state the compositor sets before calling a shot: the shot's lighting mood and the episode cast.
# Shots and character libraries read it, so the storyboard (episode.json) decides colour and the code carries it out.
state = {'mood': 'day', 'cast': {}}
