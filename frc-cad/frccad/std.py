"""FRC standard dimensions. Every value is in INCHES.

Sources (checked Dec 2026):
- AndyMark FRC structure standards: #10 holes 0.196" tight / 0.201" clearance,
  1/4-20 clearance 0.256", 1/2" hole pitch, 2x1 and 1x1 tube in 1/16" and 1/8" wall,
  flanged 1/2" hex bearings with 1.125" OD.
- WCP framing docs: 1x1, 2x1, 2x2 punched tube, 1/16", 3/32", 1/8" wall, 0.50" pitch.
- WCP system standards: rounded hex corner circles 10.25 mm (3/8") and 13.75 mm (1/2").
- WCP Kraken X60 specs: #10-32 holes on a 2.000" bolt circle at 30 deg increments,
  0.75" pilot boss (same boss as CIM/MiniCIM/NEO/Falcon).
- WCP gears doc: CC = PD1/2 + PD2/2 + extra; extra 0.0015-0.003" standard; 20DP default.
- WCP belts doc: HTD = 5 mm pitch, GT2 = 3 mm pitch.
- AndyMark FR8ZZ-Hex: 1/2" hex ID, 1.125" OD, 0.312" wide, 0.062" flange.
- AndyMark FR62RS-Hex: 3/8" hex ID, 0.875" OD, 0.280" wide, 0.975" flange OD, 0.065" flange.
"""

MM = 1 / 25.4  # one millimetre in inches

# ---- Hole / bore profiles -------------------------------------------------
# ("circle", diameter) or ("hex", across_flats, corner_circle_diameter or None)
HOLES = {
    # fasteners
    "#10": ("circle", 0.196),        # #10-32 close fit (punched-tube standard)
    "#10-free": ("circle", 0.201),   # #10-32 free fit (AndyMark pre-drilled tube)
    "#10-tap": ("circle", 0.159),    # #21 drill, tap #10-32
    "#8": ("circle", 0.170),         # #8-32 clearance (#29 drill is the tap)
    "1/4": ("circle", 0.257),        # 1/4-20 clearance
    "1/4-tap": ("circle", 0.201),    # #7 drill, tap 1/4-20
    "rivet-3/16": ("circle", 0.191), # #11 drill for 3/16" POP rivets
    # bearing bores (press/slip fit to bearing OD; nominal)
    "FR8": ("circle", 1.125),        # 1/2" hex / 1/2" round flanged bearing
    "FR6": ("circle", 0.875),        # 3/8" hex / 3/8" round flanged bearing
    "R4": ("circle", 0.500),         # 1/4" ID x 1/2" OD bearing
    # shafts
    "hex1/2": ("hex", 0.500, None),              # sharp 1/2" hex, nominal
    "hex3/8": ("hex", 0.375, None),
    "rhex1/2": ("hex", 0.500, 13.75 * MM),       # rounded (Thunder/Rev style) hex
    "rhex3/8": ("hex", 0.375, 10.25 * MM),
    "round1/2": ("circle", 0.505),               # clearance for 1/2" round/rounded hex
    "round3/8": ("circle", 0.380),
    # motors
    "motor-pilot": ("circle", 0.760),  # clears the 0.75" pilot boss
}

# Hex bores cut into plates/pulleys need clearance; added to flats.
HEX_CLEARANCE = 0.003

# ---- Stock ------------------------------------------------------------------
TUBE_SIZES = {"2x1": (2.0, 1.0), "1x1": (1.0, 1.0), "2x2": (2.0, 2.0), "1.5x1.5": (1.5, 1.5)}
WALLS = (1 / 16, 3 / 32, 1 / 8)
PLATE_THICKNESS = (1 / 16, 3 / 32, 1 / 8, 3 / 16, 1 / 4)
HOLE_PITCH = 0.5

# ---- Motors -------------------------------------------------------------------
MOTOR_BOLT_CIRCLE = 2.0      # diameter, #10-32 holes
MOTOR_PILOT_BOSS = 0.75

# ---- Materials (lb / in^3) ----------------------------------------------------
DENSITY = {
    "6061": 0.0975,
    "5052": 0.0968,
    "7075": 0.1015,
    "steel": 0.284,
    "polycarb": 0.0433,
    "hdpe": 0.0347,
    "delrin": 0.0510,
    "pla": 0.0448,
    "nylon": 0.0412,
    "carbon": 0.0560,
}

# ---- Machining ------------------------------------------------------------------
MIN_INSIDE_RADIUS = 0.125   # 1/4" end mill; use 0.0625 for a 1/8" end mill
