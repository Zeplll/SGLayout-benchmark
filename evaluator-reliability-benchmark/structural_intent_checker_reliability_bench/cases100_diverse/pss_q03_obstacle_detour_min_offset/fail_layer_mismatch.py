import gdsfactory as gf

p = gf.Path()
p.append(gf.path.straight(length=45.0))
p.append(gf.path.arc(radius=15.0, angle=90.0))
p.append(gf.path.straight(length=45.0))

xs = gf.cross_section.cross_section(
    width=0.5,
    layer=(2, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
)

c = gf.Component('pss_q03_obstacle_detour_min_offset_f1')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

