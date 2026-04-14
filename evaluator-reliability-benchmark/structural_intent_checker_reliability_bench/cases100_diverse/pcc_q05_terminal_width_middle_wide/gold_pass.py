import gdsfactory as gf

c = gf.Component('pcc_q05_terminal_width_middle_wide_gold')
s1 = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
t1 = c << gf.components.taper(length=10.0, width1=0.5, width2=1.2, layer=(1, 0))
s2 = c << gf.components.straight(length=24.0, width=1.2, layer=(1, 0))
t2 = c << gf.components.taper(length=10.0, width1=1.2, width2=0.5, layer=(1, 0))
s3 = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
t1.connect('o1', s1.ports['o2'])
s2.connect('o1', t1.ports['o2'])
t2.connect('o1', s2.ports['o2'])
s3.connect('o1', t2.ports['o2'])
c.add_port('o1', port=s1.ports['o1'])
c.add_port('o2', port=s3.ports['o2'])

