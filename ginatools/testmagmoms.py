from ginatools import parse

# Run the function and print output
mag_moments = parse.read_outcar("/work_bgfs/g/gmpantano/RuO2/bulk/3_SOC/100/1_scf/OUTCAR")

#Print extracted data
print("\n=== Extracted Magnetic Moment Data ===")
for key, value in mag_moments.items():
    print(f"Component: {key}")
    print(f"Shape: {value.shape}")  # Shape should match number of atoms
    print("Magnetic Moments:")
    print("'s'  'p'  'd'  'tot'")
    print(value[:])  # Print full extracted moments
    print("-" * 40)

#Print final stacked magnetic moments (x, y, z per atom)
print("\n === Magnetic Moments ===")
print("Format: [Mx My Mz] (or [Mz] for spin-polarized)")
print("Unit: Bohr Magneton, μ_B")
print(mag_moments['total_magnetic_moments'])
#print(str(mag_moments['total_magnetic_moments']).replace("[", "").replace("]", ""))
