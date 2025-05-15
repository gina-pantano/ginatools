#!/home/g/gmpantano/miniconda3/bin/python3

## IMPORT PACKAGES ##
import os
import sys
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib import image as mpimg

# GLOBAL PLOTTING PARAMETERS
plt.rcParams["figure.dpi"] = 150
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["figure.figsize"] = (8, 6)
plt.rcParams['font.size'] = 16

## READ WANNIER BAND STRUCTURE FILES ##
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


## READ DFT BANDSTRUCTURE DATA OBTAINED FROM VASPKIT (no Fermi level set!!) ##
def read_dftband(dft_dir):
    
    # Paths to required files
    dft_file = os.path.join(dft_dir, 'BAND.dat')
    file = open(dft_file, 'r')
    
    # Units of Kpoints and Eigenvalues #
    comment = file.readline().split()
    k_unit = comment[0]
    E_unit = comment[1]
    print(f"Kpoints: {k_unit} and Energy: {E_unit}")
    
    # Number of Kpoints and Bands #
    info = file.readline().split()
    NKPTS = int(info[4])
    NBANDS = int(info[5])
    print(f"Number of Kpoints: {NKPTS}")
    print(f"Number of Bands: {NBANDS}")
    
    # Band structrue data (first indice is band index, second kpoint, third energy (SOC vs spinpol -> not yet))
    data = np.zeros((NBANDS, NKPTS, 2), dtype=float)
    
    k = 0
    for line in file:
        line = line.strip()
        if line.startswith('# Band-Index:'):
            
            # Assuming 'Band-Index: X' format -> extract band index
            parts = line.split()
            current_band_index = int(parts[-1])-1 
            
            k = 0 #Reset kpoint counter
            
        elif line and not line.startswith('#'):  # Not a comment or empty line
            
            kpoint, eigenvalue = map(float, line.split())
            
            data[current_band_index, k, 0] = kpoint
            data[current_band_index, k, 1] = eigenvalue
            
            k += 1
            
    return data

## GENERATE BAND STRUCTURE PLOTS FOR TO COMPARE EACH WANNIER90 BAND STRUCTURE ##
def create_plots(dft_bands, wann_kpts, wann_bands, labels, positions, save_dir, Ef):
    
    # # Create a plot for the DFT band structure
    # plt.figure()
    
    # for band in dft_bands:
    #     plt.plot(band[:,0], band[:,1] - Ef, color='black')
    
    # # Save the first figure with only the DFT bands
    # plt.title("DFT Band Structure")
    # plt.xlabel("K-points")
    # plt.ylabel("Energy - E_F (eV)")
    # plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
    # plt.xlim(min(dft_bands[0,:,0]), max(dft_bands[0,:,0]))
    # plt.ylim(-4, 4)
    # plt.savefig(os.path.join(save_dir, 'dft_bands.png'))
    # plt.close()

    # Add each Wannier90 band one by one
    for i, band in enumerate(wann_bands):
        plt.figure()
        for band_dft in dft_bands:
            plt.plot(band_dft[:,0], band_dft[:,1] - Ef, color='black', linewidth=2)  # Plot DFT band
        
        # Plot the current Wannier90 band
        plt.plot(wann_kpts, band[:,1] - Ef, color='red', linestyle='--', linewidth=2)  # Plot Wannier90 band
        plt.plot([], [], color='black', label='DFT', linewidth=3,linestyle='solid')  # dummy line for legend
        plt.plot([], [], color='red', label='w90', linewidth=3,linestyle='dashed')  # dummy line for legend
        
        # Add the Wannier90 band index as the title
        plt.title(f"Wannier90 Band Index: {i+1}")
        plt.ylabel("E - E_F (eV)")
        plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
        plt.xlim(min(wann_kpts), max(wann_kpts))
        plt.ylim(-4, 4)
        plt.xticks(positions, labels)
        plt.legend(loc='upper right')
    
        for position in positions:
            plt.axvline(x=position, color='gray', linewidth=2)  # Example vertical line at position
        
        # Save each figure
        plt.savefig(os.path.join(save_dir, f'wannier90_band_{i+1:04d}.png'))
        plt.close()

def create_animation(save_dir, output_file):
    image_files = sorted([os.path.join(save_dir, img) for img in os.listdir(save_dir) if img.endswith(".png")])

    # Set up the figure
    fig, ax = plt.subplots()
    
    # This function will be used to update the figure for each frame of the animation
    def update_frame(frame):
        img = mpimg.imread(image_files[frame])
        ax.imshow(img)
        ax.axis('off')  # Hide axes
    
    # Create the animation
    clip = animation.FuncAnimation(fig, update_frame, frames=len(image_files), interval=500, repeat=False)
    
    # Save the animation (you can change to mp4 or gif)
    clip.save(output_file, writer='imagemagick')

def main():
    # Ensure proper usage
    if len(sys.argv) != 4:
        print("Usage: bandscompare fermi_level /path/to/wannband/files /path/to/dftband/files")
        sys.exit(1)
    
    Ef = float(sys.argv[1])
    wann_dir = sys.argv[2]
    dft_dir = sys.argv[3]
    
    # Define filenames (adjust as needed)
    wann_file = os.path.join(wann_dir, 'wannier90_band.dat')
    dft_file = os.path.join(dft_dir, 'BAND.dat')

    if not os.path.isfile(wann_file) or not os.path.isfile(dft_file):
        print("Error: Required band files not found in provided directories.")
        sys.exit(1)
        
    wann_kpts, wann_bands, labels, positions = read_wannband(wann_dir)
    dft_bands = read_dftband(dft_dir)
    
    # ## PLOT WANNIER BANDS ##
    # for band in wann_bands:
    #     plt.plot(wann_kpts, band[:,1]-Ef, color='red')
        
    # # for position in positions:
    # #     plt.axvline(x=position, color='black', linestyle='--')

    # # # Set custom ticks on the x-axis
    # # plt.xticks(positions, labels)
    
    # ## PLOT DFT BANDS ##
    # #print(dft_bands[0])
    # for band in dft_bands:
    #     plt.plot(band[:,0], band[:,1]-Ef, color='black', linestyle='--')   
    # # for band in dft_bands:
    # #     plot.plot(band[:,0], band[:,1]-Ef, color='black', linestyle='--')
    
    # ## PLOT DESIGN COMMANDS ##
    # plt.plot([], [], color='black', label='DFT', linewidth=3,linestyle='solid')  # dummy line for legend
    # plt.plot([], [], color='red', label='w90', linewidth=3,linestyle='dashed')  # dummy line for legend
    # plt.axhline(y=0,linewidth=0.75, color='k', alpha=0.5) #Fermi level
    
    # plt.xlim(min(wann_kpts), max(wann_kpts))
    # plt.ylim(-4, 4)
    # plt.title("DFT vs Wannier90 Interpolated Band Structure")
    # plt.ylabel("E - Ef (eV)")
    # plt.legend(loc='upper right')
    
    # plt.savefig('/home/gmpantano/scripts/dftvwannbs.png')

    # Create a directory to save the plots
    save_dir = 'bands_plots'
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # Create plots
    create_plots(dft_bands, wann_kpts, wann_bands, labels, positions, save_dir, Ef)
    
    #Create an animation
    create_animation(save_dir, 'bands_animation.gif')

if __name__ == "__main__":
    main()

