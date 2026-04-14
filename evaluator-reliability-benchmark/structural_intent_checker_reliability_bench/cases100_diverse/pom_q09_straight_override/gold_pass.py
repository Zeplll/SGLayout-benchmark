import gdsfactory as gf

xs = gf.cross_section.cross_section(
    layer=(5, 0),
)

c = gf.components.straight(length=80.0, cross_section=xs).copy()
c.name = 'pom_q09_straight_override_gold'

