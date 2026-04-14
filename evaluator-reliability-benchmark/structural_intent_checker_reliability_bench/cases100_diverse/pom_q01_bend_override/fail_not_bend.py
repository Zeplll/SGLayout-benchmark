import gdsfactory as gf

c = gf.components.straight(length=40.0, width=0.8, layer=(2, 0)).copy()
c.name = 'pom_q01_bend_override_f4'

