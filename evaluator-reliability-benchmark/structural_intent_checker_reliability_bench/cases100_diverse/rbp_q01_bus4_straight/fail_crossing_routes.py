import gdsfactory as gf

c = gf.Component('rbp_q01_bus4_straight_f4')
c.add_polygon([(0.0, -0.25), (250.0, 29.75), (250.0, 30.25), (0.0, 0.25)], layer=(1, 0))
c.add_port('in_0', center=(0.0, 0.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_0', center=(250.0, 30.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 9.75), (250.0, 19.75), (250.0, 20.25), (0.0, 10.25)], layer=(1, 0))
c.add_port('in_1', center=(0.0, 10.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_1', center=(250.0, 20.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 19.75), (250.0, 9.75), (250.0, 10.25), (0.0, 20.25)], layer=(1, 0))
c.add_port('in_2', center=(0.0, 20.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_2', center=(250.0, 10.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')
c.add_polygon([(0.0, 29.75), (250.0, -0.25), (250.0, 0.25), (0.0, 30.25)], layer=(1, 0))
c.add_port('in_3', center=(0.0, 30.0), width=0.5, orientation=180.0, layer=(1, 0), port_type='optical')
c.add_port('out_3', center=(250.0, 0.0), width=0.5, orientation=0.0, layer=(1, 0), port_type='optical')

