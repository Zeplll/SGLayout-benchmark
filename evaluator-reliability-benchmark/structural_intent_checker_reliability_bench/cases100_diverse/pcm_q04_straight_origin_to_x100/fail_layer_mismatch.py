import gdsfactory as gf

c = gf.components.straight(length=100.0, width=0.5, layer=(2, 0)).copy()
c.name = 'pcm_q04_straight_origin_to_x100_f1'

