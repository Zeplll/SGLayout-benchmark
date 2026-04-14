import gdsfactory as gf

c = gf.Component('gpc_q03_two_rect_sep_ratio_gold')
c.add_polygon([(-40.0, -10.0), (-10.0, -10.0), (-10.0, 10.0), (-40.0, 10.0)], layer=(2, 0))
c.add_polygon([(-5.0, -8.0), (7.0, -8.0), (7.0, 8.0), (-5.0, 8.0)], layer=(2, 0))

