import gdsfactory as gf

c = gf.Component('gpc_q03_two_rect_sep_ratio_f2')
c.add_polygon([(-40.0, -10.0), (-10.0, -10.0), (-10.0, 10.0), (-40.0, 10.0)], layer=(2, 0))
c.add_polygon([(-15.0, -8.0), (-3.0, -8.0), (-3.0, 8.0), (-15.0, 8.0)], layer=(2, 0))

