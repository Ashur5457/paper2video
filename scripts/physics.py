"""MuJoCo simulations: sim/<name>.py in the job -> build/sim/<name>.js, played back by replay() in engine/space.js.

A sim file defines  SECONDS = 6
                    def xml(): return "<mujoco>...</mujoco>"
and may define      def control(model, data, t): ...   # called before every step
"""
import json, runpy

FPS = 24


def run(job, src):
    import mujoco
    import numpy as np
    sim = runpy.run_path(str(src))
    model = mujoco.MjModel.from_xml_string(sim["xml"]())
    data = mujoco.MjData(model)
    control = sim.get("control", lambda model, data, t: None)
    frames, quat = [], np.zeros(4)
    for i in range(round(sim["SECONDS"] * FPS) + 1):
        while data.time < i / FPS:
            control(model, data, data.time)
            mujoco.mj_step(model, data)
        mujoco.mj_forward(model, data)
        row = []
        for n in range(model.ngeom):
            mujoco.mju_mat2Quat(quat, data.geom_xmat[n])
            row += [*data.geom_xpos[n], *quat]
        if not np.isfinite(row).all() or data.warning[mujoco.mjtWarning.mjWARN_BADQACC].number:
            raise SystemExit(f"{src.name}: the simulation blew up at {i / FPS:.2f} s; use a smaller timestep")
        frames.append([round(float(v), 4) for v in row])
    kind = {int(v): k[7:].lower() for k, v in vars(mujoco.mjtGeom).items() if k.startswith("mjGEOM_")}
    geoms = [dict(name=model.geom(n).name, type=kind[int(model.geom_type[n])], size=model.geom_size[n].round(5).tolist(), rgba=model.geom_rgba[n].round(3).tolist())
             for n in range(model.ngeom)]
    out = job.build / "sim" / f"{src.stem}.js"
    out.parent.mkdir(exist_ok=True)
    out.write_text(f"SIM[{json.dumps(src.stem)}] = {json.dumps(dict(fps=FPS, geoms=geoms, frames=frames))};", encoding="utf-8")
    return out


def scripts(job):
    """playback files, simulated again only when the sim file changed"""
    out = []
    for src in sorted((job.dir / "sim").glob("*.py")):
        f = job.build / "sim" / f"{src.stem}.js"
        if not f.exists() or f.stat().st_mtime < src.stat().st_mtime:
            print("simulate", src.name, flush=True)
            run(job, src)
        out.append(f)
    return out
