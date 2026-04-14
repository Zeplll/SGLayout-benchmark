import gdsfactory as gf

c = gf.Component('pss_q03_obstacle_detour_min_offset_f4')
a = c << gf.components.straight(length=40.0, width=0.5, layer=(1, 0))
b = c << gf.components.straight(length=40.0, width=0.5, layer=(1, 0))
b.movex(65.0)
b.movey(18.0)
c.add_port('o1', port=a.ports['o1'])
c.add_port('o2', port=b.ports['o2'])

