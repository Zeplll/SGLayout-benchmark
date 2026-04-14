import gdsfactory as gf

c = gf.Component('mct_q07_bend_transition_gold')
s1 = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
t1 = c << gf.components.taper(length=8.0, width1=0.5, width2=1.0, layer=(1, 0))
bend = c << gf.components.bend_circular(radius=10.0, angle=90.0, width=1.0, layer=(1, 0))
t2 = c << gf.components.taper(length=8.0, width1=1.0, width2=1.5, layer=(1, 0))
s3 = c << gf.components.straight(length=20.0, width=1.5, layer=(1, 0))
t1.connect('o1', s1.ports['o2'])
bend.connect('o1', t1.ports['o2'])
t2.connect('o1', bend.ports['o2'])
s3.connect('o1', t2.ports['o2'])
c.add_port('o1', port=s1.ports['o1'])
c.add_port('o2', port=s3.ports['o2'])

