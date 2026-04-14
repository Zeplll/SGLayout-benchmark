import gdsfactory as gf

c = gf.Component('gpc_q02_connected_area_aspect_f4')
c.add_polygon([(-40.0, -11.0), (-5.0, -11.0), (-5.0, 11.0), (-40.0, 11.0)], layer=(1, 0))
c.add_polygon([(5.0, -11.0), (40.0, -11.0), (40.0, 11.0), (5.0, 11.0)], layer=(1, 0))

