import gdsfactory as gf

c = gf.Component('mct_q01_narrow_wide_narrow_taper_f3')
s1 = c << gf.components.straight(length=20.0, width=0.45, layer=(1, 0))
s2 = c << gf.components.straight(length=24.0, width=1.0, layer=(1, 0))
s3 = c << gf.components.straight(length=20.0, width=0.45, layer=(1, 0))
s2.connect('o1', s1.ports['o2'], allow_width_mismatch=True)
s3.connect('o1', s2.ports['o2'], allow_width_mismatch=True)
c.add_port('o1', port=s1.ports['o1'])
c.add_port('o2', port=s3.ports['o2'])

