import gdsfactory as gf

p = gf.Path()
# Route from (0,0) to (100,0) with minimum vertical clearance above
# a 20x20 keep-out centered at (50,0): centerline target y ~= +10.5.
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
    width=0.5,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
)

c = gf.Component('pss_q03_obstacle_detour_min_offset_gold')
route = p.extrude(xs)
r = c.add_ref(route)
c.add_ports(r.ports)

