import gdsfactory as gf

c = gf.components.bend_euler(radius=20.0, width=0.5, layer=(2, 0)).copy()
c.name = 'pom_q01_bend_override_f2'

