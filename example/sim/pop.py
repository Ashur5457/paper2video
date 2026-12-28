# Grains thrown up by the burning gel. Left: open plate. Right: the same throws inside a walled cover.
import random
SECONDS = 8
PILES, GRAINS, R = 4, 18, 0.06
COLOUR = [".54 .32 .13 1", ".84 .6 .2 1", ".2 .55 .5 1", ".6 .3 .3 1"]
rnd = random.Random(3)
kicks = {}


def xml():
    s = '<geom type="box" name="plate" size="5.1 .62 .05" pos="0 0 -.05" rgba=".9 .92 .94 1" friction="1 .02 .02"/>'
    for i in range(PILES + 1):
        s += f'<geom type="box" name="wall{i}" size=".04 .6 .8" pos="{0.6 + i} 0 .8" rgba=".5 .56 .6 1"/>'
    for y in (-.9, .9):  # unseen sides so that nothing leaves the picture
        s += f'<geom type="box" size="5.5 .3 4" pos="0 {y} 4" rgba="0 0 0 0"/>'
    for x in (-5.3, 5.3):
        s += f'<geom type="box" size=".3 1 4" pos="{x} 0 4" rgba="0 0 0 0"/>'
    n = 0
    for x0 in (-4.1, 1.1):
        for p in range(PILES):
            for k in range(GRAINS):
                x, y, z = x0 + p + rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), .08 + .1 * (k // 5)
                s += f'<body pos="{x:.3f} {y:.3f} {z:.3f}"><freejoint/><geom type="sphere" name="g{n}" size="{R}" density="800" rgba="{COLOUR[p]}" friction="1 .02 .02" condim="4"/></body>'
                n += 1
    half = PILES * GRAINS
    for k in range(half):  # the same throw on both sides
        kicks[k] = kicks[k + half] = (rnd.uniform(.8, 5.5), rnd.uniform(-1.5, 1.5), rnd.uniform(3.2, 5))
    return f'<mujoco><option timestep=".003"/><worldbody>{s}</worldbody></mujoco>'


done = set()


def control(model, data, t):
    for k, (when, vx, vz) in kicks.items():
        if t >= when and k not in done:
            done.add(k)
            data.qvel[6 * k] += vx
            data.qvel[6 * k + 2] += vz
