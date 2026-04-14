import gdsfactory as gf

c = gf.Component('hdr_q02_param_sweep_5_instances_f3')
c.add_polygon([(0.0, 0.0), (8.0, 0.0), (8.0, 8.0), (0.0, 8.0)], layer=(1, 0))
c.add_polygon([(35.0, 0.0), (43.0, 0.0), (43.0, 8.0), (35.0, 8.0)], layer=(1, 0))
c.add_polygon([(70.0, 0.0), (78.0, 0.0), (78.0, 8.0), (70.0, 8.0)], layer=(1, 0))
c.add_polygon([(105.0, 0.0), (113.0, 0.0), (113.0, 8.0), (105.0, 8.0)], layer=(1, 0))
c.add_polygon([(140.0, 0.0), (148.0, 0.0), (148.0, 8.0), (140.0, 8.0)], layer=(1, 0))

