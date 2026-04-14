import gdsfactory as gf

c = gf.Component('pcc_q01_waveguide_len_width_layer_f4')
a = c << gf.components.straight(length=40.0, width=0.55, layer=(1, 0))
b = c << gf.components.straight(length=40.0, width=0.55, layer=(1, 0))
b.movex(65.0)
b.movey(8.0)
c.add_port('o1', port=a.ports['o1'])
c.add_port('o2', port=b.ports['o2'])

