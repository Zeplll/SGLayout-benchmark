import gdsfactory as gf

c = gf.Component('bcm_q04_cross_with_via_f4')
c.add_polygon([(-40.0, -0.5), (40.0, -0.5), (40.0, 0.5), (-40.0, 0.5)], layer=(1, 0))
c.add_polygon([(-1.5, -40.0), (1.5, -40.0), (1.5, 40.0), (-1.5, 40.0)], layer=(2, 0))
c.add_polygon([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], layer=(3, 0))

