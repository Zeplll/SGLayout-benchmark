import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_gold')

lt = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
rt = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
lb = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))
rb = c << gf.components.straight(length=20.0, width=0.5, layer=(1, 0))

lt.move((0.0, 5.0))
rt.move((20.0, 5.0))
lb.move((0.0, -5.0))
rb.move((20.0, -5.0))

c.add_port('in_top', port=lt.ports['o1'])
c.add_port('in_bot', port=lb.ports['o1'])
c.add_port('out_top', port=rt.ports['o2'])
c.add_port('out_bot', port=rb.ports['o2'])

