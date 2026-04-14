import gdsfactory as gf

c = gf.Component('pcm_q11_four_ports_left_right_f2')
c.add_polygon([(0.0, 4.75), (25.0, 4.75), (25.0, 5.25), (0.0, 5.25)], layer=(1, 0))
c.add_polygon([(0.0, -5.25), (25.0, -5.25), (25.0, -4.75), (0.0, -4.75)], layer=(1, 0))
c.add_polygon([(24.75, 4.75), (25.25, 4.75), (25.25, 18.0), (24.75, 18.0)], layer=(1, 0))
c.add_polygon([(24.75, -18.0), (25.25, -18.0), (25.25, -4.75), (24.75, -4.75)], layer=(1, 0))

c.add_port('p1', center=(0.0, 5.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('p2', center=(0.0, -5.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('p3', center=(25.0, 18.0), width=0.5, orientation=90.0, layer=(1, 0), port_type='optical')
c.add_port('p4', center=(25.0, -18.0), width=0.5, orientation=270.0, layer=(1, 0), port_type='optical')

