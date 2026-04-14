import gdsfactory as gf

p = gf.Path()
# Same macro detour geometry as gold; only width is slightly off-spec.
radius = 4.0
y_target = 10.5
vertical_leg = y_target - 2.0 * radius

p.append(gf.path.straight(length=35.0))
p.append(gf.path.arc(radius=radius, angle=90.0))
p.append(gf.path.straight(length=vertical_leg))
p.append(gf.path.arc(radius=radius, angle=-90.0))
p.append(gf.path.straight(length=20.0))
p.append(gf.path.arc(radius=radius, angle=-90.0))
p.append(gf.path.straight(length=vertical_leg))
p.append(gf.path.arc(radius=radius, angle=90.0))
p.append(gf.path.straight(length=29.0))

xs = gf.cross_section.cross_section(
    width=0.6,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
)

c = gf.Component('pss_q03_obstacle_detour_min_offset_f2')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

