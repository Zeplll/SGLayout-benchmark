import gdsfactory as gf

c = gf.Component('pss_q05_five_tapers_sequence_f2')
t_0 = c << gf.components.taper(length=10.0, width1=0.5, width2=2.0, layer=(1, 0))
t_0.move((0.0, 0.0))
t_1 = c << gf.components.taper(length=20.0, width1=0.5, width2=2.0, layer=(1, 0))
t_1.move((0.0, 14.0))
t_2 = c << gf.components.taper(length=35.0, width1=0.5, width2=2.0, layer=(1, 0))
t_2.move((0.0, 28.0))
t_3 = c << gf.components.taper(length=40.0, width1=0.5, width2=2.0, layer=(1, 0))
t_3.move((0.0, 42.0))
t_4 = c << gf.components.taper(length=50.0, width1=0.5, width2=2.0, layer=(1, 0))
t_4.move((0.0, 56.0))

