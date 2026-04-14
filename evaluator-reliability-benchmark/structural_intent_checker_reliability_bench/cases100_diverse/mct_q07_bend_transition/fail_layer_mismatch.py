import gdsfactory as gf

c = gf.Component('mct_q07_bend_transition_f1')
s = c << gf.components.straight(length=60.0, width=0.5, layer=(2, 0))
c.add_port('o1', port=s.ports['o1'])
c.add_port('o2', port=s.ports['o2'])

