import gdsfactory as gf

c = gf.components.bend_euler(radius=20.0, width=0.8, layer=(1, 0)).copy()
c.name = 'pom_q01_bend_override_f1'

