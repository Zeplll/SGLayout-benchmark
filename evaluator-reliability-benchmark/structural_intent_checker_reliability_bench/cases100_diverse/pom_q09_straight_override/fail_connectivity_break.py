import gdsfactory as gf

c = gf.Component('pom_q09_straight_override_f4')
a = c << gf.components.straight(length=40.0, width=1.2, layer=(3, 0))
b = c << gf.components.straight(length=40.0, width=1.2, layer=(3, 0))
b.movex(65.0)
b.movey(10.0)
c.add_port('o1', port=a.ports['o1'])
c.add_port('o2', port=b.ports['o2'])

