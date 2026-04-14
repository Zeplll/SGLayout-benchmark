import gdsfactory as gf

c = gf.Component('bcm_q04_cross_with_via_gold')
c.add_polygon([(-40.0, -1.0), (40.0, -1.0), (40.0, 1.0), (-40.0, 1.0)], layer=(1, 0))
c.add_polygon([(-2.0, -40.0), (2.0, -40.0), (2.0, 40.0), (-2.0, 40.0)], layer=(2, 0))
c.add_polygon([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)], layer=(3, 0))

