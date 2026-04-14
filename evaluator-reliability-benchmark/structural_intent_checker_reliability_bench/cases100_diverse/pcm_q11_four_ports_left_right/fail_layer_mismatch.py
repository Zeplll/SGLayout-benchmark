import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_f1')
c.add_polygon([(0.0, 4.75), (40.0, 4.75), (40.0, 5.25), (0.0, 5.25)], layer=(2, 0))
c.add_polygon([(0.0, -5.25), (40.0, -5.25), (40.0, -4.75), (0.0, -4.75)], layer=(2, 0))
c.add_port('in_top', center=(0.0, 5.0), width=0.5, orientation=180.0, layer=(2, 0), port_type='optical')
c.add_port('in_bot', center=(0.0, -5.0), width=0.5, orientation=180.0, layer=(2, 0), port_type='optical')
c.add_port('out_top', center=(40.0, 5.0), width=0.5, orientation=0.0, layer=(2, 0), port_type='optical')
c.add_port('out_bot', center=(40.0, -5.0), width=0.5, orientation=0.0, layer=(2, 0), port_type='optical')

