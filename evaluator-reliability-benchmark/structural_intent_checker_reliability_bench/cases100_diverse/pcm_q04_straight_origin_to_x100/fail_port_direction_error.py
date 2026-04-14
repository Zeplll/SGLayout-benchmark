import gdsfactory as gf

p = gf.Path()
p.append(gf.path.straight(length=20.0))
p.append(gf.path.arc(radius=10.0, angle=90.0))
p.append(gf.path.straight(length=20.0))

xs = gf.cross_section.cross_section(
    width=0.5,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
)

c = gf.Component('pcm_q04_straight_origin_to_x100_f3')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

