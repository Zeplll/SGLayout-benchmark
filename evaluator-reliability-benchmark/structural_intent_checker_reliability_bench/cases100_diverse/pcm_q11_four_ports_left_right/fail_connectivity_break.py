import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_f4')
a = c << gf.components.straight(length=40.0, width=0.5, layer=(1, 0))
b = c << gf.components.straight(length=40.0, width=0.5, layer=(1, 0))
b.movex(65.0)
b.movey(22.0)
c.add_port('o1', port=a.ports['o1'])
c.add_port('o2', port=b.ports['o2'])

