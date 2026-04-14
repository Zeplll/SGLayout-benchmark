import gdsfactory as gf

xs = gf.cross_section.cross_section(
    width=0.6,
    layer=(1, 0),
    port_names=('o1', 'o2'),
    port_types=('optical', 'optical'),
    bbox_layers=[(2, 0), (3, 0)],
    bbox_offsets=[1.0, 2.0],
)

c = gf.components.bend_euler(radius=20.0, cross_section=xs).copy()
c.name = 'pom_q01_bend_override_gold'

