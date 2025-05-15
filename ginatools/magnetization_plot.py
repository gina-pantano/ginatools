import numpy as np
import matplotlib.pyplot as plt
import argparse

def read_poscar(filename):
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # Read scaling factor and lattice vectors
    scale = float(lines[1].strip())
    lattice_vectors = np.array([list(map(float, lines[i].split())) for i in range(2, 5)]) * scale
    
    # Read atom types and counts
    atom_types = lines[5].split()
    atom_counts = list(map(int, lines[6].split()))
    total_atoms = sum(atom_counts)
    
    # Read atomic positions
    positions = np.array([list(map(float, lines[i].split())) for i in range(8, 8 + total_atoms)])
    
    return atom_types, atom_counts, positions, lattice_vectors

def read_outcar(filename):
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # Find the start of the magnetization section
    mag_moments = {'x': [], 'y': [], 'z': []}
    for i, line in enumerate(lines):
        if "magnetization (x)" in line:
            mag_moments['x'] = extract_magnetization(lines, i)
        elif "magnetization (y)" in line:
            mag_moments['y'] = extract_magnetization(lines, i)
        elif "magnetization (z)" in line:
            mag_moments['z'] = extract_magnetization(lines, i)
    
    # Check if y and z components exist
    if len(mag_moments['y']) == 0:
        mag_moments.pop('y')
    if len(mag_moments['z']) == 0:
        mag_moments.pop('z')
    
    return mag_moments

def extract_magnetization(lines, start_index):
    magnetization = []
    for line in lines[start_index + 4:]:
        if line.strip() == '--------------------------------------------------':
            break
        data = list(map(float, line.split()[1:]))
        magnetization.append(data)
    return np.array(magnetization)

def main(poscar_file, outcar_file, atomic_layer_index, component, atom_type, output_file):
    # Read data
    atom_types, atom_counts, positions, lattice_vectors = read_poscar(poscar_file)
    mag_moments = read_outcar(outcar_file)

    # Create arrays for each atomic species
    start_idx = 0
    pos_arrays = {}
    magmom_arrays = { 'x': {}, 'y': {}, 'z': {} }
    
    for i, atom_type in enumerate(atom_types):
        end_idx = start_idx + atom_counts[i]
        pos_arrays[atom_type] = positions[start_idx:end_idx]
        magmom_arrays['x'][atom_type] = mag_moments['x'][start_idx:end_idx, :]
        if 'y' in mag_moments:
            magmom_arrays['y'][atom_type] = mag_moments['y'][start_idx:end_idx, :]
        if 'z' in mag_moments:
            magmom_arrays['z'][atom_type] = mag_moments['z'][start_idx:end_idx, :]
        start_idx = end_idx
    
    # Sort by x component of atomic positions
    for atom_type in atom_types:
        indices = np.argsort(pos_arrays[atom_type][:,0])
        sorted_positions = positions[indices]

        pos_arrays[atom_type], magmom_arrays['x'][atom_type] = sorted_positions, magmom_arrays['x'][atom_type][indices]
        if 'y' in mag_moments:
            _, magmom_arrays['y'][atom_type] = sorted_positions, magmom_arrays['y'][atom_type][indices]
        if 'z' in mag_moments:
            _, magmom_arrays['z'][atom_type] = sorted_positions, magmom_arrays['z'][atom_type][indices]
    
    return pos_arrays, magmom_arrays

    # Plot magnetic moments for the specified component and atom type
    x = np.arange(1, atomic_layer_index + 1)
    fig, ax = plt.subplots(figsize=(12, 4))
    
    if component in magmom_arrays:
        plt.plot(x, magmom_arrays[component][atom_type][:, atomic_layer_index], color='black', marker='o', markeredgecolor='black', linewidth=2, label=f'{atom_type} M{component}')
    else:
        print(f"Component '{component}' not found in magnetization data.")
        return
    
    plt.axhline(y=0, lw=0.75, linestyle="--", color="gray")
    plt.ylabel(r"Magnetic Moment ($\mu_{B}$)")
    plt.xlabel("Atomic Layer Index")
    plt.legend(loc='upper right', shadow=True)
    plt.ylim(-1.3, 1.3)
    plt.savefig(output_file)
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Post-process VASP data to produce magnetization plot.")
    parser.add_argument("poscar_file", type=str, help="Path to the POSCAR file")
    parser.add_argument("outcar_file", type=str, help="Path to the OUTCAR file")
    parser.add_argument("atomic_layer_index", type=int, help="Atomic layer index to plot")
    parser.add_argument("component", type=str, choices=['x', 'y', 'z'], help="Magnetic moment component to plot (x, y, or z)")
    parser.add_argument("atom_type", type=str, help="Atom type to plot (e.g., Ru, O)")
    parser.add_argument("output_file", type=str, help="Name of the output PNG file")

    args = parser.parse_args()
    main(args.poscar_file, args.outcar_file, args.atomic_layer_index, args.component, args.atom_type, args.output_file)

