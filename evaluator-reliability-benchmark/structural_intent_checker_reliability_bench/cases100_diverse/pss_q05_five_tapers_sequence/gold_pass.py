import gdsfactory as gf

c = gf.Component('pss_q05_five_tapers_sequence_gold')
t_0 = c << gf.components.taper(length=10.0, width1=0.5, width2=2.0, layer=(1, 0))
t_0.move((0.0, 0.0))
t_1 = c << gf.components.taper(length=20.0, width1=0.5, width2=2.0, layer=(1, 0))
t_1.move((0.0, 12.0))
t_2 = c << gf.components.taper(length=30.0, width1=0.5, width2=2.0, layer=(1, 0))
t_2.move((0.0, 24.0))
t_3 = c << gf.components.taper(length=40.0, width1=0.5, width2=2.0, layer=(1, 0))
t_3.move((0.0, 36.0))
t_4 = c << gf.components.taper(length=50.0, width1=0.5, width2=2.0, layer=(1, 0))
t_4.move((0.0, 48.0))

