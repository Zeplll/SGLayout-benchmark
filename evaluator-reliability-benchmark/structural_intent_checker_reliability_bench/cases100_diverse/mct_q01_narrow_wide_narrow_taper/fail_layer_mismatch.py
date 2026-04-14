import gdsfactory as gf

c = gf.Component('mct_q01_narrow_wide_narrow_taper_f1')
s = c << gf.components.straight(length=60.0, width=0.45, layer=(2, 0))
c.add_port('o1', port=s.ports['o1'])
c.add_port('o2', port=s.ports['o2'])

