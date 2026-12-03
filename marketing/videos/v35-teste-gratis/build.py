import json
t=open('index.tpl.html').read().replace('/*WORDS*/',open('words.json').read())
open('index.html','w').write(t)
