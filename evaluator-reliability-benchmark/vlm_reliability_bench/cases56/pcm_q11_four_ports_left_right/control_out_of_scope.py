import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_f3')
ref = c << gf.components.coupler(gap=0.3, length=12.0)

c.add_port('in_top', center=ref.ports['o2'].center, width=0.5, orientation=180.0, layer=(1, 0), port_type='electrical')
c.add_port('in_bot', center=ref.ports['o1'].center, width=0.5, orientation=180.0, layer=(1, 0), port_type='electrical')
c.add_port('out_top', center=ref.ports['o3'].center, width=0.5, orientation=0.0, layer=(1, 0), port_type='electrical')
c.add_port('out_bot', center=ref.ports['o4'].center, width=0.5, orientation=0.0, layer=(1, 0), port_type='electrical')

