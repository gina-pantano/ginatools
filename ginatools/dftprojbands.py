#!/home/g/gmpantano/miniconda3/bin/python3

## IMPORT PACKAGES ##
import os
import sys
import numpy as np
import matplotlib.pyplot as plt

# GLOBAL PLOTTING PARAMETERS
plt.rcParams["figure.dpi"] = 150
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["figure.figsize"] = (8, 6)
plt.rcParams['font.size'] = 16


def read_dftband(dft_dir):
    
    dft_file = os.path.join(dft_dir, 'BAND.dat')
    file = open(dft_file, 'r')
    
    # Units of Kpoints and Eigenvalues #
    comment = file.readline().split()
    k_unit = comment[0]
    E_unit = comment[1]
    #print(f"Units: {k_unit} and {E_unit}")
    
    # Number of Kpoints and Bands #
    info = file.readline().split()
    NKPTS = int(info[4])
    NBANDS = int(info[5])
    #print(f"Number of Kpoints: {NKPTS}")
    #print(f"Number of Bands: {NBANDS}")
    #print(NKPTS)
    # Dictionary to hold data, with band index as key
    data = np.zeros((NBANDS, NKPTS, 2), dtype=float)

    # Current band index
    #current_band_index = None
    
    n = 0
    for line in file:
        line = line.strip()
        #print(line)
        if line.startswith('# Band-Index:'):  # Band index header found
            # Extract band index
            parts = line.split()
            #print(parts)
            current_band_index = int(parts[-1])-1 # Assuming 'Band-Index: X' format
            #data[current_band_index] = []  # Initialize list for this band
            n = 0
            
        elif line and not line.startswith('#'):  # Not a comment or empty line
            # Parse kpoint and eigenvalue
            #print(line.split())
            kpoint, eigenvalue = map(float, line.split())
            
            data[current_band_index,n,0] = kpoint
            data[current_band_index,n,1] = eigenvalue
            
            n += 1
            #print(line)
            #print(n, kpoint, eigenvalue)
            
    ## GET TICK LABELS ##
    # Read the custom tick data from the KLABELS file
    tick_data = []
    dft_label = os.path.join(dft_dir, 'KLABELS')
    with open(dft_label, 'r') as f:
        # Skip header lines or unwanted lines
        lines = f.readlines()
        for line in lines:  # Starting from the third line to skip header
            parts = line.split()
            if len(parts) == 2:  # Ensure the line has exactly two parts
                label = parts[0]  # The label for the tick (first column)
                position = float(parts[1])  # The position for the tick (second column)
                tick_data.append((label, position))

    # Unpack the tick data into labels and positions
    labels, positions = zip(*tick_data)
    
    return data, labels, positions

def main():
    # Ensure proper usage
    if len(sys.argv) != 3:
        print("Usage: dftbands fermi_level /path/to/dftband/files")
        sys.exit(1)
    
    Ef = float(sys.argv[1])
    dft_dir = sys.argv[2]
    
    # Define filenames (adjust as needed)
    dft_file = os.path.join(dft_dir, 'BAND.dat')
    dft_label = os.path.join(dft_dir, 'KLABELS')

    if not os.path.isfile(dft_file) and not os.path.isfile(dft_label) :
        print("Error: Required band file not found in provided directory.")
        sys.exit(1)
        
    dft_bands, labels, positions = read_dftband(dft_dir)
    
    ## PLOT DFT BANDS ##
    #print(dft_bands[0])
    for band in dft_bands:
        plt.plot(band[:,0], band[:,1]-Ef, color='black')   
 
    ## PLOT DESIGN COMMANDS ##
    print(labels)
    # Add black vertical lines at the positions from the second column of the KLABELS file
    for position in positions:
        plt.axvline(x=position, color='black')

    # Set custom ticks on the x-axis
    plt.xticks(positions, labels) 
    
    plt.plot([], [], color='black', label='SOC', linewidth=3,linestyle='solid')  # dummy line for legend
    plt.axhline(y=0,linewidth=0.75, color='k', alpha=0.5) #Fermi level
    
    plt.xlim(0.0, max(dft_bands[0,:,0]))
    plt.ylim(-4, 4)
    plt.title("DFT SOC Band Structure")
    plt.ylabel("E - Ef (eV)")
    plt.legend(loc='upper right')
    
    plt.savefig('dftbs.png')

if __name__ == "__main__":
    main()


