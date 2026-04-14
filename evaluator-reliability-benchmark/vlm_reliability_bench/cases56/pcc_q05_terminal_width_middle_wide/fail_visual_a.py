import gdsfactory as gf

c = gf.Component('pcc_q05_terminal_width_middle_wide_f3')
route = c << gf.components.straight(length=64.0, width=0.5, layer=(1, 0))
detached_block = c << gf.components.straight(length=24.0, width=1.2, layer=(1, 0))
detached_block.move((20.0, 6.0))

c.add_port('o1', port=route.ports['o1'])
c.add_port('o2', port=route.ports['o2'])

