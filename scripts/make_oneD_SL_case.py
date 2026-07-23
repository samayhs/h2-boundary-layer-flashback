#!/usr/bin/env python3
"""Generate the pseudo-1D S_L verification case (v0.5 gate).

A 30 mm x 1-cell duct with every lateral face `empty`: pure 1D premixed
flame. Inlet velocity is set to Cantera's S_L (H2_Li, phi=1, 300 K, 1 atm),
so a matching in-solver flame speed holds the front stationary; any drift
rate is the flame-speed discrepancy:  S_L(DeepFlame) = U_in - dx_front/dt.

Usage:  python3 make_oneD_SL_case.py <2D-case-src> <out-case-dir>
Copies numerics/chemistry dicts from the validated 2D case; writes the
1D-specific mesh, fields, setFields and controlDict.
"""
import os, shutil, sys

SRC = sys.argv[1]
OUT = sys.argv[2]
SL = 2.3209          # Cantera ground truth, chemistry/sL_phi1.json
TAD = 2380           # slab temperature
YH2, YO2, YH2O = 0.02852, 0.22635, 0.25487

HDR = """/*--------------------------------*- C++ -*----------------------------------*\\
  =========                 |
  \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\\\    /   O peration     | Website:  https://openfoam.org
    \\\\  /    A nd           | Version:  7
     \\\\/     M anipulation  |
\\*---------------------------------------------------------------------------*/
FoamFile
{{
    version     2.0;
    format      ascii;
    class       {cls};
    location    "{loc}";
    object      {obj};
}}
// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

"""

def write(path, cls, loc, obj, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(HDR.format(cls=cls, loc=loc, obj=obj))
        f.write(body)
        f.write("\n// ************************************************************************* //\n")

def scalar_field(obj, internal, inlet_bc):
    return f"""dimensions      [0 0 0 0 0 0 0];

internalField   uniform {internal};

boundaryField
{{
    inlet
    {{
{inlet_bc}
    }}
    outlet
    {{
        type            zeroGradient;
    }}
    sides
    {{
        type            empty;
    }}
}}
"""

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
# numerics + chemistry copied from the validated 2D case
shutil.copytree(os.path.join(SRC, "constant"), os.path.join(OUT, "constant"))
os.makedirs(os.path.join(OUT, "system"))
for f in ("fvSchemes", "fvSolution"):
    shutil.copy(os.path.join(SRC, "system", f), os.path.join(OUT, "system", f))

write(os.path.join(OUT, "system/blockMeshDict"), "dictionary", "system", "blockMeshDict", f"""
// Pseudo-1D duct: 30 mm x 0.1 mm x 0.1 mm, 600 x 1 x 1 cells (dx = 50 um,
// same streamwise resolution as the 2D flashback case). All lateral faces
// empty -> strictly 1D.

convertToMeters 0.001;

vertices
(
    ( 0  0  0) (30  0  0) (30  0.1  0) ( 0  0.1  0)
    ( 0  0  0.1) (30  0  0.1) (30  0.1  0.1) ( 0  0.1  0.1)
);

blocks
(
    hex (0 1 2 3 4 5 6 7) (600 1 1) simpleGrading (1 1 1)
);

edges ();

boundary
(
    inlet  {{ type patch; faces ((0 4 7 3)); }}
    outlet {{ type patch; faces ((2 6 5 1)); }}
    sides
    {{
        type empty;
        faces ((1 5 4 0) (3 7 6 2) (0 3 2 1) (4 5 6 7));
    }}
);

mergePatchPairs ();
""")

write(os.path.join(OUT, "system/controlDict"), "dictionary", "system", "controlDict", f"""
application     dfLowMachFoam;

startFrom       startTime;
startTime       0;
stopAt          endTime;
// 5 ms: enough to measure front drift well after ignition transients
endTime         0.005;
deltaT          1e-7;
maxDeltaT       2e-6;
adjustTimeStep  yes;
maxCo           0.4;
writeControl    adjustableRunTime;
writeInterval   2.5e-4;
purgeWrite      0;
writeFormat     ascii;
writePrecision  8;
writeCompression on;
timeFormat      general;
timePrecision   6;
runTimeModifiable true;
""")

write(os.path.join(OUT, "system/setFieldsDict"), "dictionary", "system", "setFieldsDict", f"""
defaultFieldValues
(
    volScalarFieldValue T    300
    volScalarFieldValue H2   {YH2}
    volScalarFieldValue O2   {YO2}
    volScalarFieldValue H2O  0
);

regions
(
    boxToCell
    {{
        box (0.015 -1 -1) (0.031 1 1);
        fieldValues
        (
            volScalarFieldValue T    {TAD}
            volScalarFieldValue H2   0
            volScalarFieldValue O2   0
            volScalarFieldValue H2O  {YH2O}
        );
    }}
);
""")

write(os.path.join(OUT, "0/U"), "volVectorField", "0", "U", f"""dimensions      [0 1 -1 0 0 0 0];

// Inlet velocity = Cantera S_L({SL} m/s): a matching in-solver flame speed
// holds the front stationary; drift rate = flame-speed error.
internalField   uniform ({SL} 0 0);

boundaryField
{{
    inlet
    {{
        type            fixedValue;
        value           uniform ({SL} 0 0);
    }}
    outlet
    {{
        type            inletOutlet;
        inletValue      uniform (0 0 0);
        value           uniform ({SL} 0 0);
    }}
    sides
    {{
        type            empty;
    }}
}}
""")

write(os.path.join(OUT, "0/p"), "volScalarField", "0", "p", """dimensions      [1 -1 -2 0 0 0 0];

internalField   uniform 101325;

boundaryField
{
    inlet
    {
        type            zeroGradient;
    }
    outlet
    {
        type            waveTransmissive;
        gamma           1.4;
        value           uniform 101325;
    }
    sides
    {
        type            empty;
    }
}
""")

write(os.path.join(OUT, "0/T"), "volScalarField", "0", "T",
      scalar_field("T", "300", "        type            fixedValue;\n        value           uniform 300;")
      .replace("dimensions      [0 0 0 0 0 0 0];", "dimensions      [0 0 0 1 0 0 0];"))

for name, val in (("H2", YH2), ("O2", YO2), ("N2", 0.74513), ("H2O", 0), ("Ydefault", 0)):
    write(os.path.join(OUT, f"0/{name}"), "volScalarField", "0", name,
          scalar_field(name, val,
                       f"        type            fixedValue;\n        value           uniform {val};"))

print("1D S_L verification case written to", OUT)
