import gdsfactory as gf

c = gf.Component('gpc_q02_connected_area_aspect_f3')
c.add_polygon([(-20.0, -20.0), (20.0, -20.0), (20.0, 20.0), (-20.0, 20.0)], layer=(1, 0))

