## IMPORT PACKAGES ##
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
import matplotlib.animation as animation
from matplotlib import image as mpimg

##### VASP FILE PARSING FUNCTIONS ##### 
# Read POSCAR #
def read_poscar(filename):
    """
    Reads the POSCAR file and extracts crystal structure parameters:
    Parameters:
        filename (str): Path to the POSCAR file.

    Returns:
        atom_types (list of str): ['Ru', 'O', etc.]
        atom_counts (list of integers): [26, 56, etc.]
        positions (2D numpy array):
        lattice_vector (2D numpy array):
    
    """
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # Read scaling factor and lattice vectors with scaling factor
    scale = float(lines[1].strip())
    lattice_vectors = np.array([list(map(float, lines[i].split())) for i in range(2, 5)]) * scale
    
    # Read atom types and counts
    atom_types = lines[5].split()
    atom_counts = list(map(int, lines[6].split()))
    total_atoms = sum(atom_counts)
    
    # Read atomic positions
    positions = np.array([list(map(float, lines[i].split())) for i in range(8, 8 + total_atoms)])
    
    return atom_types, atom_counts, positions, lattice_vectors


# Read Magnetic Moments from OUTCAR #
def read_magmoms_outcar(filename):
    """
    Reads magnetic moments from a VASP OUTCAR file and extracts per-atom magnetic moments.

    - For spin-polarized calculations, extracts only the x component.
    - For noncollinear SOC calculations, extracts x, y, and z components.
    
    Parameters:
        filename (str): Path to the OUTCAR file.

    Returns:
        dict: A dictionary containing:
              - {'x': np.array, 'y': np.array, 'z': np.array} for noncollinear calculations.
              - {'x': np.array} for spin-polarized calculations.
              - 'total_magnetic_moments' (np.array) containing the stacked per-atom moments including all components.
    """
    with open(filename, 'r') as file:
        lines = file.readlines()
    
    # Initialize dictionary for magnetic moments
    mag_moments = {'x': [], 'y': [], 'z': []}

    # Find the magnetization sections and extract data
    for i, line in enumerate(lines):
        if "magnetization (x)" in line:
            mag_moments['x'] = extract_magnetization(lines, i)
        elif "magnetization (y)" in line:
            mag_moments['y'] = extract_magnetization(lines, i)
        elif "magnetization (z)" in line:
            mag_moments['z'] = extract_magnetization(lines, i)
    
    # Remove empty components (in case of spin-polarized calculations)
    if len(mag_moments['y']) == 0:
        mag_moments.pop('y')
    if len(mag_moments['z']) == 0:
        mag_moments.pop('z')

    # Stack per-atom magnetic moments
    if 'y' in mag_moments and 'z' in mag_moments:
        # Noncollinear SOC: Stack x, y, and z for each atom
        total_magnetic_moments = np.column_stack((mag_moments['x'][:, 3],  # x total moment
                                                  mag_moments['y'][:, 3],  # y total moment
                                                  mag_moments['z'][:, 3])) # z total moment
    else:
        # Spin-polarized: Only x is present, rename it to z
        total_magnetic_moments = np.column_stack((mag_moments['x'][:, 3],))  # Only z total moment
    
    # Store total magnetic moments in dictionary
    mag_moments['total_magnetic_moments'] = total_magnetic_moments

    return mag_moments

def extract_magnetization(lines, start_index):
    """
    Extracts the magnetic moment values from the OUTCAR file.

    Parameters:
        lines (list): List of all lines in the OUTCAR file.
        start_index (int): Line index where the magnetization section starts.

    Returns:
        np.array: An array containing the magnetic moments.
    """
    magnetization = []
    for line in lines[start_index + 4:]:
        if "----" in line:  # Stop when section ends
            break
        data = list(map(float, line.split()[1:]))  # Skip atom index
        magnetization.append(data)

    return np.array(magnetization)


# Read vapskit BAND.dat and KLABELS file for band structure plot #
def read_dftband(dft_dir):
    """
    Reads VASP BAND.dat file and extracts k-points and eigenvalues.

    - Detects if the file is from a spin-polarized (3 columns) or SOC (2 columns) calculation.
    - Stores data in a NumPy array with appropriate shape.
    - Extracts custom k-point tick labels from KLABELS file.

    Parameters:
        dft_dir (str): Path to the directory containing BAND.dat.

    Returns:
        data (np.array): (NBANDS, NKPTS, 2 or 3) array with:
                         - (k-point, eigenvalue) for SOC calculations.
                         - (k-point, spin-up, spin-down) for spin-polarized calculations.
        labels (list): Tick labels for k-point positions.
        positions (list): Tick positions for k-point labels.
    """
    
    # Open the BAND.dat file to read
    dft_file = os.path.join(dft_dir, 'BAND.dat')
    with open(dft_file, 'r') as file:
        
        # Units of Kpoints and Eigenvalues #
        comment = file.readline().split()
        k_unit = comment[0]
        E_unit = comment[1]

        # Number of Kpoints and Bands #
        info = file.readline().split()
        print(info)
        NKPTS = int(info[4])
        NBANDS = int(info[5])
     
        # Read the first data line to determine number of columns
        first_data_line = None
        for line in file:
            if line.strip() and not line.startswith('#'):
                first_data_line = line.strip().split()
                break  # Found the first data line, exit loop

        # Determine if spin-polarized or SOC based on column count
        if len(first_data_line) == 3:
            spin_polarized = True  # Spin-polarized calculation (k-point, spin-up, spin-down)
            data = np.zeros((NBANDS, NKPTS, 3), dtype=float)
        else:
            spin_polarized = False  # Noncollinear SOC (k-point, eigenvalue)
            data = np.zeros((NBANDS, NKPTS, 2), dtype=float)

        # Reset file pointer and skip headers again
        file.seek(0)
        for _ in range(2):  # Skip the first two lines (header)
            file.readline()

        n = 0
        current_band_index = -1  # Track which band we're in

        for line in file:
            line = line.strip()
            
            if line.startswith('# Band-Index:'):  # Band index header found
                current_band_index = int(line.split()[-1]) - 1  # Get the band index
                n = 0  # Reset k-point counter
                
            elif line and not line.startswith('#'):  # Not a comment or empty line
                values = list(map(float, line.split()))
                
                # Store k-point and eigenvalues
                if spin_polarized:
                    data[current_band_index, n, 0] = values[0]  # k-point
                    data[current_band_index, n, 1] = values[1]  # Spin-up eigenvalue
                    data[current_band_index, n, 2] = values[2]  # Spin-down eigenvalue
                else:
                    data[current_band_index, n, 0] = values[0]  # k-point
                    data[current_band_index, n, 1] = values[1]  # Eigenvalue

                n += 1  # Move to next k-point

    ## GET TICK LABELS ##
    tick_data = []
    dft_label = os.path.join(dft_dir, 'KLABELS')

    with open(dft_label, 'r') as f:
        lines = f.readlines()
        for line in lines:
            parts = line.split()
            if len(parts) == 2:  # Ensure it has exactly two parts
                label = parts[0]  # The label for the tick (first column)
                position = float(parts[1])  # The position for the tick (second column)
                tick_data.append((label, position))

    # Unpack the tick data into labels and positions
    labels, positions = zip(*tick_data)

    return data, labels, positions



##### Wannier90 FILE PARSING FUNCTIONS ##### 
# Read Wannier90 interpolated bandstructure data + label info files wannier90_band.dat and wannier90_band.labelinfo.dat #
def read_wannband(wann_dir):
        
    # Paths to required files
    wann_file = os.path.join(wann_dir, 'wannier90_band.dat')
    wann_label = os.path.join(wann_dir, 'wannier90_band.labelinfo.dat')
    
    # Obtain band structure data from wannier90_band.dat
    wann_data = np.loadtxt(wann_file)
    wann_kpoints = np.unique(wann_data[:, 0])
    wann_bands = np.reshape(wann_data, (len(wann_data) // len(wann_kpoints), len(wann_kpoints), 2))
    
    ## OBTAIN BAND STRUCTURE HIGH SYMMETRY LABELS ##
    tick_data = []

    with open(wann_label, 'r') as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 6:  # Ensure line contains high symmetry point
                label = parts[0]  # High symmetry point label
                position = float(parts[2])  # Highy symmetry point position
                tick_data.append((label, position))

    # Create lists for high symmetry point labels and positions
    labels, positions = zip(*tick_data)
    
    return wann_kpoints, wann_bands, labels, positions

# Read Wannier90 interpolated bandstructure data + label info files wannier90_band.dat and wannier90_band.labelinfo.dat #
def read_wannbandproj(wann_dir):
        
    # Paths to required files
    wann_file = os.path.join(wann_dir, 'wannier90_band.dat')
    wann_label = os.path.join(wann_dir, 'wannier90_band.labelinfo.dat')
    wann_kpt = os.path.join(wann_dir, 'wannier90_band.kpt')

    # Obtain band structure data from wannier90_band.dat
    wann_data = np.loadtxt(wann_file)
    wann_kpoints = np.loadtxt(wann_kpt,skiprows=1)
    wann_bands = np.reshape(wann_data, (len(wann_data) // len(wann_kpoints), len(wann_kpoints), 3))
    
    ## OBTAIN BAND STRUCTURE HIGH SYMMETRY LABELS ##
    tick_data = []

    with open(wann_label, 'r') as f:
        for line in f:
            parts = line.split()
            if len(parts) >= 6:  # Ensure line contains high symmetry point
                label = parts[0]  # High symmetry point label
                position = float(parts[2])  # Highy symmetry point position
                tick_data.append((label, position))

    # Create lists for high symmetry point labels and positions
    labels, positions = zip(*tick_data)
    
    return wann_kpoints, wann_bands, labels, positions
