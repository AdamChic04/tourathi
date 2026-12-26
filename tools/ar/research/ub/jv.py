import json; from jviews import look
json.dump([look((8,2.5,48),(-2,4,0),w=1000,h=560,f=.75),look((-46,3,40),(-14,5,0),w=1000,h=560,f=.75),look((45,34,52),(-2,0,-12),w=1000,h=640,f=.95),look((-10,24,8),(0,2,-24),w=1000,h=640,f=.7)],open('views.json','w'))
