import gdsfactory as gf

c = gf.Component('rbp_q01_bus4_straight_f3')
c.add_polygon([(0.0, -0.25), (250.0, -0.25), (250.0, 0.25), (0.0, 0.25)], layer=(1, 0))
c.add_port('in_0', center=(0.0, 0.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_0', center=(250.0, 0.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 3.75), (250.0, 3.75), (250.0, 4.25), (0.0, 4.25)], layer=(1, 0))
c.add_port('in_1', center=(0.0, 4.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_1', center=(250.0, 4.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 7.75), (250.0, 7.75), (250.0, 8.25), (0.0, 8.25)], layer=(1, 0))
c.add_port('in_2', center=(0.0, 8.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_2', center=(250.0, 8.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 11.75), (250.0, 11.75), (250.0, 12.25), (0.0, 12.25)], layer=(1, 0))
c.add_port('in_3', center=(0.0, 12.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_3', center=(250.0, 12.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')

