import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# ------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------
st.set_page_config(
    page_title="Gear Train Ratio Calculator | Mr. Pythons",
    page_icon="⚙️",
    layout="wide",
)

# ------------------------------------------------------------------
# TEAM DETAILS  (edit names / enrollment numbers here)
# ------------------------------------------------------------------
TEAM = [
    {"name": "Lalluvadiya Jenil Sagarbhai", "enrollment": "25012251210001"},
    {"name": "Valand Akshit", "enrollment": "enrollment": "25012251210007"},
    {"name": "Team Member 3", "enrollment": "enrollment": "25012251210006"},
    {"name": "Team Member 4", "enrollment": "enrollment": "24012250670909"},
]
PROGRAM = "Diploma in Automation & Robotics Engineering"
COLLEGE = "Lok Jagruti Kendra University"
CLASS_NAME = "Mech-Robo-3B"

DEPTH = 4.0  # gear face width in 3D (module = 1)


# ------------------------------------------------------------------
# 3D GEAR VIEWER (Three.js)
# ------------------------------------------------------------------
def build_layout(mode, simple_teeth, stages):
    """Returns the list of gears with positions and how they connect."""
    gears = []
    if mode == "Simple gear train":
        x = 0.0
        for i, n in enumerate(simple_teeth):
            if i > 0:
                x += simple_teeth[i - 1] / 2 + n / 2
            gears.append(
                {"N": n, "x": x, "z": 0.0, "mesh": i - 1 if i > 0 else -1, "same": -1}
            )
    else:
        z = 0.0
        prev_driven = -1
        for i, (nd, nn) in enumerate(stages):
            if i == 0:
                gears.append({"N": nd, "x": 0.0, "z": 0.0, "mesh": -1, "same": -1})
            else:
                z += DEPTH + 1.5
                gears.append(
                    {
                        "N": nd,
                        "x": gears[prev_driven]["x"],
                        "z": z,
                        "mesh": -1,
                        "same": prev_driven,
                    }
                )
            driver_idx = len(gears) - 1
            x = gears[driver_idx]["x"] + nd / 2 + nn / 2
            gears.append({"N": nn, "x": x, "z": z, "mesh": driver_idx, "same": -1})
            prev_driven = len(gears) - 1
    return gears


def gear_3d(gears, speed=1.0, height=520):
    cfg = json.dumps({"gears": gears})
    html = """
<style>
  html,body{margin:0;padding:0;background:#0e1117;overflow:hidden;}
  #c{width:100%;height:100vh;cursor:grab;}
  #hint{position:absolute;left:10px;bottom:8px;color:#9aa4ad;font:12px sans-serif;}
</style>
<div id="c"></div>
<div id="hint">Drag to rotate &bull; Scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const CFG = __CFG__;
const DEPTH = __DEPTH__;
const SPEED = __SPEED__;
const m = 1;
const el = document.getElementById('c');
const W = () => el.clientWidth || 800;
const H = () => el.clientHeight || 500;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0e1117);
const camera = new THREE.PerspectiveCamera(40, W() / H(), 0.1, 2000);
const renderer = new THREE.WebGLRenderer({antialias: true});
renderer.setPixelRatio(window.devicePixelRatio || 1);
renderer.setSize(W(), H());
el.appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0xffffff, 0.55));
const l1 = new THREE.DirectionalLight(0xffffff, 0.9); l1.position.set(30, 40, 60); scene.add(l1);
const l2 = new THREE.DirectionalLight(0x88aaff, 0.5); l2.position.set(-50, -20, 30); scene.add(l2);
const l3 = new THREE.DirectionalLight(0xffeedd, 0.4); l3.position.set(0, -50, -40); scene.add(l3);

function makeGear(N, color) {
  const r = m * N / 2, ro = r + m, rr = r - 1.25 * m, p = 2 * Math.PI / N;
  const s = new THREE.Shape();
  for (let i = 0; i < N; i++) {
    const a = i * p;
    [[rr, -0.30], [ro, -0.15], [ro, 0.15], [rr, 0.30], [rr, 0.5]].forEach((q, k) => {
      const x = q[0] * Math.cos(a + q[1] * p), y = q[0] * Math.sin(a + q[1] * p);
      (i === 0 && k === 0) ? s.moveTo(x, y) : s.lineTo(x, y);
    });
  }
  s.closePath();
  const bore = new THREE.Path(); bore.absarc(0, 0, Math.max(r * 0.16, 0.9), 0, Math.PI * 2, true);
  s.holes.push(bore);
  if (N >= 20) {
    for (let i = 0; i < 6; i++) {
      const a = i * Math.PI / 3, h = new THREE.Path();
      h.absarc(rr * 0.62 * Math.cos(a), rr * 0.62 * Math.sin(a), rr * 0.16, 0, Math.PI * 2, true);
      s.holes.push(h);
    }
  }
  const g = new THREE.ExtrudeGeometry(s, {
    depth: DEPTH, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.15,
    bevelSegments: 2, curveSegments: 12
  });
  g.translate(0, 0, -DEPTH / 2);
  const grp = new THREE.Group();
  grp.add(new THREE.Mesh(g, new THREE.MeshPhongMaterial({color: color, shininess: 90, specular: 0xffffff})));
  const hubG = new THREE.CylinderGeometry(Math.max(r * 0.28, 1.4), Math.max(r * 0.28, 1.4), DEPTH + 1, 40);
  hubG.rotateX(Math.PI / 2);
  grp.add(new THREE.Mesh(hubG, new THREE.MeshPhongMaterial({color: 0x9aa4ad, shininess: 120})));
  const shG = new THREE.CylinderGeometry(0.8, 0.8, DEPTH + 5, 24);
  shG.rotateX(Math.PI / 2);
  grp.add(new THREE.Mesh(shG, new THREE.MeshPhongMaterial({color: 0x4a5056, shininess: 150})));
  return grp;
}

const palette = [0xc0792b, 0x5b8db8, 0x6aa84f, 0xb5495b, 0x8e7cc3, 0xd6a23a, 0x3fa7a3, 0x999999];
let minX = 1e9, maxX = -1e9, minZ = 1e9, maxZ = -1e9, maxR = 0;
CFG.gears.forEach(g => {
  minX = Math.min(minX, g.x - g.N / 2 - 1); maxX = Math.max(maxX, g.x + g.N / 2 + 1);
  minZ = Math.min(minZ, g.z - DEPTH / 2); maxZ = Math.max(maxZ, g.z + DEPTH / 2);
  maxR = Math.max(maxR, g.N / 2 + 1);
});
const cx = (minX + maxX) / 2, cz = (minZ + maxZ) / 2;

const world = new THREE.Group();
const objs = CFG.gears.map((g, i) => {
  const o = makeGear(g.N, palette[i % palette.length]);
  o.position.set(g.x - cx, 0, g.z - cz);
  world.add(o);
  if (g.same >= 0) {                       // shared shaft between compound stages
    const pg = CFG.gears[g.same];
    const len = Math.abs(g.z - pg.z) + DEPTH;
    const sg = new THREE.CylinderGeometry(0.9, 0.9, len, 24); sg.rotateX(Math.PI / 2);
    const sh = new THREE.Mesh(sg, new THREE.MeshPhongMaterial({color: 0x6b727a, shininess: 150}));
    sh.position.set(g.x - cx, 0, (g.z + pg.z) / 2 - cz);
    world.add(sh);
  }
  return o;
});
scene.add(world);
world.rotation.x = -0.35; world.rotation.y = 0.45;

let dist = 100;
function fit() {
  const aspect = W() / H();
  const t = Math.tan(20 * Math.PI / 180);
  dist = Math.max((maxX - minX) / aspect, 2 * maxR) / (2 * t) * 1.15 + (maxZ - minZ) / 2 + 5;
  camera.aspect = aspect; camera.updateProjectionMatrix();
  camera.position.set(0, 0, dist);
}
fit();

let drag = false, px = 0, py = 0;
const cv = renderer.domElement;
cv.addEventListener('mousedown', e => { drag = true; px = e.clientX; py = e.clientY; cv.style.cursor = 'grabbing'; });
window.addEventListener('mouseup', () => { drag = false; cv.style.cursor = 'grab'; });
window.addEventListener('mousemove', e => {
  if (!drag) return;
  world.rotation.y += (e.clientX - px) * 0.01; world.rotation.x += (e.clientY - py) * 0.01;
  px = e.clientX; py = e.clientY;
});
cv.addEventListener('touchstart', e => { drag = true; px = e.touches[0].clientX; py = e.touches[0].clientY; });
cv.addEventListener('touchend', () => drag = false);
cv.addEventListener('touchmove', e => {
  if (!drag) return;
  world.rotation.y += (e.touches[0].clientX - px) * 0.01; world.rotation.x += (e.touches[0].clientY - py) * 0.01;
  px = e.touches[0].clientX; py = e.touches[0].clientY;
});
cv.addEventListener('wheel', e => {
  e.preventDefault();
  camera.position.z = Math.min(Math.max(camera.position.z + e.deltaY * 0.05, dist * 0.3), dist * 2.5);
}, {passive: false});
window.addEventListener('resize', () => { renderer.setSize(W(), H()); fit(); });

let t = 0;
const ang = [];
(function loop() {
  requestAnimationFrame(loop);
  t += 0.01 * SPEED;
  CFG.gears.forEach((g, i) => {
    if (i === 0) ang[i] = t;
    else if (g.same >= 0) ang[i] = ang[g.same];
    else if (g.mesh >= 0) {
      const p = CFG.gears[g.mesh];
      ang[i] = Math.PI + Math.PI / g.N - ang[g.mesh] * p.N / g.N;   // opposite direction, teeth meshed
    } else ang[i] = 0;
    objs[i].rotation.z = ang[i];
  });
  renderer.render(scene, camera);
})();
</script>
"""
    html = (
        html.replace("__CFG__", cfg)
        .replace("__DEPTH__", str(DEPTH))
        .replace("__SPEED__", str(float(speed)))
    )
    components.html(html, height=height)


# ------------------------------------------------------------------
# HEADER
# ------------------------------------------------------------------
st.title("⚙️ Gear Train Ratio Calculator")
st.caption("Mr. Pythons  |  Calculate gear ratio, output speed, torque and see real 3D meshing gears")

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
with st.sidebar:
    st.header("Settings")
    mode = st.radio("Gear train type", ["Simple gear train", "Compound gear train"])
    input_rpm = st.number_input("Input speed (RPM)", min_value=0.1, value=1000.0, step=10.0)
    input_torque = st.number_input("Input torque (N·m)", min_value=0.0, value=5.0, step=0.5)
    eff_mesh = st.slider("Efficiency per gear mesh (%)", 80, 100, 98)
    anim_speed = st.slider("3D animation speed", 0.1, 5.0, 1.0, 0.1)

# ------------------------------------------------------------------
# INPUTS
# ------------------------------------------------------------------
tab_calc, tab_3d, tab_formula, tab_about = st.tabs(
    ["🧮 Calculator", "🛠️ 3D Gear Model", "📘 Formulas", "👥 Team"]
)

simple_teeth, stages = [], []

with tab_calc:
    if mode == "Simple gear train":
        n_gears = st.slider("Number of gears", 2, 6, 3)
        st.write("Enter the number of teeth. Gear 1 is the driver (input), the last gear is the output. "
                 "Gears in between are idlers.")
        cols = st.columns(n_gears)
        defaults = [20, 30, 40, 25, 35, 45]
        for i in range(n_gears):
            with cols[i]:
                label = "Driver" if i == 0 else ("Output" if i == n_gears - 1 else "Idler")
                simple_teeth.append(
                    st.number_input(f"Gear {i + 1} ({label})", 8, 120, defaults[i], key=f"s{i}")
                )
    else:
        n_stages = st.slider("Number of stages", 1, 4, 2)
        st.write("Each stage has a driver and a driven gear. The driven gear of one stage sits on the "
                 "same shaft as the driver of the next stage.")
        d_def = [[20, 40], [18, 36], [20, 30], [18, 27]]
        for i in range(n_stages):
            c1, c2 = st.columns(2)
            with c1:
                nd = st.number_input(f"Stage {i + 1} – Driver teeth", 8, 120, d_def[i][0], key=f"d{i}")
            with c2:
                nn = st.number_input(f"Stage {i + 1} – Driven teeth", 8, 120, d_def[i][1], key=f"n{i}")
            stages.append((nd, nn))

    all_teeth = simple_teeth if mode == "Simple gear train" else [x for s in stages for x in s]
    if min(all_teeth) < 17:
        st.warning("Gears with fewer than 17 teeth may suffer undercutting (20° pressure angle).")

    # ---------------- calculations ----------------
    rows = []
    if mode == "Simple gear train":
        ratio = simple_teeth[-1] / simple_teeth[0]
        meshes = len(simple_teeth) - 1
        for i, n in enumerate(simple_teeth):
            rows.append(
                {
                    "Gear": f"Gear {i + 1}",
                    "Teeth": n,
                    "Speed (RPM)": round(input_rpm * simple_teeth[0] / n, 3),
                    "Direction": "Clockwise" if i % 2 == 0 else "Counter-clockwise",
                }
            )
        out_rpm = input_rpm / ratio
        out_dir = "Same as input" if meshes % 2 == 0 else "Opposite to input"
    else:
        speeds = [input_rpm]
        ratio = 1.0
        for nd, nn in stages:
            ratio *= nn / nd
            speeds.append(speeds[-1] * nd / nn)
        meshes = len(stages)
        rows.append({"Shaft": "Input shaft", "Speed (RPM)": round(speeds[0], 3),
                     "Direction": "Clockwise"})
        for i in range(1, len(speeds)):
            name = "Output shaft" if i == len(speeds) - 1 else f"Intermediate shaft {i}"
            rows.append({"Shaft": name, "Speed (RPM)": round(speeds[i], 3),
                         "Direction": "Clockwise" if i % 2 == 0 else "Counter-clockwise"})
        out_rpm = speeds[-1]
        out_dir = "Same as input" if meshes % 2 == 0 else "Opposite to input"

    eff_total = (eff_mesh / 100) ** meshes
    out_torque = input_torque * ratio * eff_total
    p_in = input_torque * 2 * 3.14159265 * input_rpm / 60
    p_out = p_in * eff_total

    st.divider()
    st.subheader("Results")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Gear ratio (i)", f"{ratio:.3f} : 1")
    m2.metric("Output speed", f"{out_rpm:.2f} RPM")
    m3.metric("Output torque", f"{out_torque:.2f} N·m")
    m4.metric("Overall efficiency", f"{eff_total * 100:.1f} %")
    m5, m6, m7 = st.columns(3)
    m5.metric("Output direction", out_dir)
    m6.metric("Input power", f"{p_in:.1f} W")
    m7.metric("Output power", f"{p_out:.1f} W")

    if ratio > 1:
        st.info("Speed reduction (torque increases).")
    elif ratio < 1:
        st.info("Speed increase (torque decreases).")
    else:
        st.info("Ratio is 1:1.")

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    key_col = "Gear" if mode == "Simple gear train" else "Shaft"
    st.bar_chart(df.set_index(key_col)["Speed (RPM)"])

with tab_3d:
    st.subheader("Real 3D meshing gears")
    st.caption("Tooth counts come from the Calculator tab. Drag to rotate the model, scroll to zoom.")
    gear_3d(build_layout(mode, simple_teeth, stages), anim_speed)

with tab_formula:
    st.subheader("Formulas used")
    st.latex(r"i = \frac{N_{\text{driven}}}{N_{\text{driver}}} = \frac{\omega_{\text{in}}}{\omega_{\text{out}}}")
    st.latex(r"i_{\text{compound}} = \frac{N_2}{N_1} \times \frac{N_4}{N_3} \times \cdots")
    st.latex(r"T_{\text{out}} = T_{\text{in}} \times i \times \eta^{\,m}")
    st.latex(r"P = \frac{2\pi N T}{60}")
    st.markdown(
        """
- **Simple train:** idler gears change direction but do not change the ratio.
- **Compound train:** two gears on one shaft rotate at the same speed, which gives large ratios in less space.
- **Direction:** every gear mesh reverses the rotation direction.
- **η** = efficiency per mesh, **m** = number of meshes.
- Gear module is taken as 1 in the 3D view, so the gear diameters are proportional to the tooth counts.
"""
    )

with tab_about:
    st.subheader("Project Team")
    st.write(f"**Program:** {PROGRAM}")
    st.write(f"**College:** {COLLEGE}")
    st.write(f"**Class:** {CLASS_NAME}")
    team_df = pd.DataFrame(
        [{"No.": i + 1, "Name": t["name"], "Enrollment No.": t["enrollment"]}
         for i, t in enumerate(TEAM)]
    )
    st.table(team_df.set_index("No."))
