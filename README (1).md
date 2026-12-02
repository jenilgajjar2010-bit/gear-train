# ⚙️ Gear Train Ratio Calculator | Mr. Pythons

A Streamlit web app to calculate the **gear ratio, output speed, output torque, direction and efficiency**
of simple and compound gear trains, with a **real-looking 3D model of meshing gears**.

🔗 Live app: https://ger-train.streamlit.app/

## Features

- Simple gear train (with idler gears) and compound gear train (up to 4 stages)
- Gear ratio, output RPM, output torque, rotation direction
- Efficiency per mesh, input / output power
- Speed table and bar chart for each gear / shaft
- **3D gears** (Three.js): real involute-style teeth, bore, hub, lightening holes, metal shading
- Gears mesh correctly and rotate at the exact speed ratio, drag to rotate and scroll to zoom
- Warning for gears with fewer than 17 teeth (undercutting)
- Formulas tab and team details tab

## Project Structure

```
├── app.py             # main Streamlit app
├── requirements.txt   # dependencies
└── README.md
```

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Replace `app.py`, `requirements.txt` and `README.md` in your GitHub repository with these files.
2. Commit and push.
3. The app at https://ger-train.streamlit.app/ updates automatically (or use **Reboot app** in Streamlit Cloud).

## Formulas

- Gear ratio: `i = N_driven / N_driver = ω_in / ω_out`
- Compound train: `i = (N2/N1) × (N4/N3) × ...`
- Output torque: `T_out = T_in × i × η^m` (η = efficiency per mesh, m = number of meshes)
- Power: `P = 2πNT / 60`

## Team

| No. | Name | Enrollment No. |
|-----|------|----------------|
| 1 | Lalluvadiya Jenil Sagarbhai | 25012251210001 |
| 2 | Team Member 2 | Enrollment No. |
| 3 | Team Member 3 | Enrollment No. |
| 4 | Team Member 4 | Enrollment No. |

**Program:** Diploma in Automation & Robotics Engineering
**College:** Lok Jagruti Kendra University
**Class:** Mech-Robo-3B

To change names or enrollment numbers, edit the `TEAM` list at the top of `app.py`.

## Tech Stack

Python, Streamlit, Pandas, Three.js (loaded from cdnjs)
