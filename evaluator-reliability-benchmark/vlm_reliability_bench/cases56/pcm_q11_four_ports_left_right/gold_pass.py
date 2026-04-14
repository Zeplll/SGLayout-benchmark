import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_gold')
ref = c << gf.components.coupler(gap=0.3, length=12.0)

c.add_port('in_top', port=ref.ports['o2'])
c.add_port('in_bot', port=ref.ports['o1'])
c.add_port('out_top', port=ref.ports['o3'])
c.add_port('out_bot', port=ref.ports['o4'])

