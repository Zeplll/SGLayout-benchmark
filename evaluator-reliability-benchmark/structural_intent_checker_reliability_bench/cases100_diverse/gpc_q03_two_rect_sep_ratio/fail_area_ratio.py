import gdsfactory as gf

c = gf.Component('gpc_q03_two_rect_sep_ratio_f3')
c.add_polygon([(-40.0, -10.0), (-20.0, -10.0), (-20.0, 10.0), (-40.0, 10.0)], layer=(2, 0))
c.add_polygon([(-5.0, -10.0), (25.0, -10.0), (25.0, 10.0), (-5.0, 10.0)], layer=(2, 0))

