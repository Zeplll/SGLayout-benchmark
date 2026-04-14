import gdsfactory as gf

c = gf.Component('mct_q01_narrow_wide_narrow_taper_f3')
route = c << gf.components.straight(length=64.0, width=0.45, layer=(1, 0))
detached_block = c << gf.components.straight(length=24.0, width=1.0, layer=(1, 0))
detached_block.move((20.0, 6.0))

c.add_port('o1', port=route.ports['o1'])
c.add_port('o2', port=route.ports['o2'])

