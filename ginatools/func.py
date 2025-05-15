## IMPORT PACKAGES ##
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
import matplotlib.animation as animation
from matplotlib import image as mpimg

def basic_plot():
    """
    Generates a string containing basic Matplotlib commands for plotting a DFT band structure.

    Returns:
        str: Copy-paste-ready script for plotting.
    """
    plot_script = """\
# Plot the high symmetry lines
for position in positions:
    plt.axvline(x=position, color='black')

# Plot legend labels
plt.plot([], [], color='blue', label=r'$\\uparrow$', linewidth=2)
plt.plot([], [], color='red', label=r'$\\downarrow$', linewidth=2, linestyle='--') 

# Plot Fermi level 
plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5) # Fermi level

# Plot style commands
plt.title("DFT with U Spin Polarized Band Structure")
plt.ylabel("E - Ef (eV)")
plt.xticks(positions, labels) 

plt.xlim(0.0, max(dft_bands[0,:,0]))
plt.ylim(-2, 2)

plt.legend(loc='upper right')

# Save figure in the same directory
plt.savefig(f'{dft_dir}/dftbs.png')"""

    print("\n=== Copy & Paste Plot Script ===\n")
    print(plot_script)

    return plot_script

def create_band_animation(save_dir, output_file):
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
    
    return

# def create_plots(dft_bands, wann_kpts, wann_bands, labels, positions, save_dir, Ef):
    
#     # # Create a plot for the DFT band structure
#     # plt.figure()
    
#     # for band in dft_bands:
#     #     plt.plot(band[:,0], band[:,1] - Ef, color='black')
    
#     # # Save the first figure with only the DFT bands
#     # plt.title("DFT Band Structure")
#     # plt.xlabel("K-points")
#     # plt.ylabel("Energy - E_F (eV)")
#     # plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
#     # plt.xlim(min(dft_bands[0,:,0]), max(dft_bands[0,:,0]))
#     # plt.ylim(-4, 4)
#     # plt.savefig(os.path.join(save_dir, 'dft_bands.png'))
#     # plt.close()

#     # Add each Wannier90 band one by one
#     for i, band in enumerate(wann_bands):
#         plt.figure()
#         for band_dft in dft_bands:
#             plt.plot(band_dft[:,0], band_dft[:,1] - Ef, color='black', linewidth=2)  # Plot DFT band
        
#         # Plot the current Wannier90 band
#         plt.plot(wann_kpts, band[:,1] - Ef, color='red', linestyle='--', linewidth=2)  # Plot Wannier90 band
#         plt.plot([], [], color='black', label='DFT', linewidth=3,linestyle='solid')  # dummy line for legend
#         plt.plot([], [], color='red', label='w90', linewidth=3,linestyle='dashed')  # dummy line for legend
        
#         # Add the Wannier90 band index as the title
#         plt.title(f"Wannier90 Band Index: {i+1}")
#         plt.ylabel("E - E_F (eV)")
#         plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
#         plt.xlim(min(wann_kpts), max(wann_kpts))
#         plt.ylim(-4, 4)
#         plt.xticks(positions, labels)
#         plt.legend(loc='upper right')
    
#         for position in positions:
#             plt.axvline(x=position, color='gray', linewidth=2)  # Example vertical line at position
        
#         # Save each figure
#         plt.savefig(os.path.join(save_dir, f'wannier90_band_{i+1:04d}.png'))
#         plt.close()

# def create_animation(save_dir, output_file):
#     image_files = sorted([os.path.join(save_dir, img) for img in os.listdir(save_dir) if img.endswith(".png")])

#     # Set up the figure
#     fig, ax = plt.subplots()
    
#     # This function will be used to update the figure for each frame of the animation
#     def update_frame(frame):
#         img = mpimg.imread(image_files[frame])
#         ax.imshow(img)
#         ax.axis('off')  # Hide axes
    
#     # Create the animation
#     clip = animation.FuncAnimation(fig, update_frame, frames=len(image_files), interval=500, repeat=False)
    
#     # Save the animation (you can change to mp4 or gif)
#     clip.save(output_file, writer='imagemagick')































# def vsort_magmom():
#     """
#     Reads POSCAR and OUTCAR files, extracts magnetic moments, and sorts them along a specified Cartesian direction.

#     Parameters:
#         poscar_file (str): Path to the POSCAR file.
#         outcar_file (str): Path to the OUTCAR file.
#         sort_direction (str): 'x', 'y', or 'z' - The Cartesian direction for sorting.
#         atom_type (str, optional): Specific atomic species to filter. If None, all are included.

#     Returns:
#         tuple: (sorted_positions, sorted_magnetic_moments) dictionaries.
#     """
#     # Read data
#     atom_types, atom_counts, positions, lattice_vectors = read_poscar(poscar_file)
#     mag_moments = read_magnetic_moments(outcar_file)  # Assumes the efficient function

#     # Determine sorting index (0 for x, 1 for y, 2 for z)
#     direction_idx = {'x': 0, 'y': 1, 'z': 2}[sort_direction]

#     # Initialize dictionaries
#     start_idx = 0
#     pos_arrays = {}
#     magmom_arrays = { 'x': {}, 'y': {}, 'z': {} }

#     # Iterate over atom types and extract positions/magnetic moments
#     for i, atype in enumerate(atom_types):
#         end_idx = start_idx + atom_counts[i]
#         pos_arrays[atype] = positions[start_idx:end_idx]
#         magmom_arrays['x'][atype] = mag_moments['x'][start_idx:end_idx, :]
        
#         if 'y' in mag_moments:
#             magmom_arrays['y'][atype] = mag_moments['y'][start_idx:end_idx, :]
#         if 'z' in mag_moments:
#             magmom_arrays['z'][atype] = mag_moments['z'][start_idx:end_idx, :]
        
#         start_idx = end_idx
    
#     # Sort by the specified Cartesian direction
#     sorted_pos_arrays = {}
#     sorted_magmom_arrays = { 'x': {}, 'y': {}, 'z': {} }

#     for atype in atom_types:
#         # Skip if filtering by atom type and this one isn't selected
#         if atom_type and atype != atom_type:
#             continue
        
#         # Get sorting indices
#         indices = np.argsort(pos_arrays[atype][:, direction_idx])

#         # Apply sorting
#         sorted_pos_arrays[atype] = pos_arrays[atype][indices]
#         sorted_magmom_arrays['x'][atype] = magmom_arrays['x'][atype][indices]
        
#         if 'y' in mag_moments:
#             sorted_magmom_arrays['y'][atype] = magmom_arrays['y'][atype][indices]
#         if 'z' in mag_moments:
#             sorted_magmom_arrays['z'][atype] = magmom_arrays['z'][atype][indices]

#     return sorted_pos_arrays, sorted_magmom_arrays

# ## POST PROCESSING FUNCTIONS ##
# def vsort_magmom():
#     """
#     Reads POSCAR and OUTCAR files, extracts magnetic moments, and sorts them along a specified Cartesian direction.

#     Parameters:
#         poscar_file (str): Path to the POSCAR file.
#         outcar_file (str): Path to the OUTCAR file.
#         sort_direction (str): 'x', 'y', or 'z' - The Cartesian direction for sorting.
#         atom_type (str, optional): Specific atomic species to filter. If None, all are included.

#     Returns:
#         tuple: (sorted_positions, sorted_magnetic_moments) dictionaries.
#     """
#     # Read data
#     atom_types, atom_counts, positions, lattice_vectors = read_poscar(poscar_file)
#     mag_moments = read_magnetic_moments(outcar_file)  # Assumes the efficient function

#     # Determine sorting index (0 for x, 1 for y, 2 for z)
#     direction_idx = {'x': 0, 'y': 1, 'z': 2}[sort_direction]

#     # Initialize dictionaries
#     start_idx = 0
#     pos_arrays = {}
#     magmom_arrays = { 'x': {}, 'y': {}, 'z': {} }

#     # Iterate over atom types and extract positions/magnetic moments
#     for i, atype in enumerate(atom_types):
#         end_idx = start_idx + atom_counts[i]
#         pos_arrays[atype] = positions[start_idx:end_idx]
#         magmom_arrays['x'][atype] = mag_moments['x'][start_idx:end_idx, :]
        
#         if 'y' in mag_moments:
#             magmom_arrays['y'][atype] = mag_moments['y'][start_idx:end_idx, :]
#         if 'z' in mag_moments:
#             magmom_arrays['z'][atype] = mag_moments['z'][start_idx:end_idx, :]
        
#         start_idx = end_idx
    
#     # Sort by the specified Cartesian direction
#     sorted_pos_arrays = {}
#     sorted_magmom_arrays = { 'x': {}, 'y': {}, 'z': {} }

#     for atype in atom_types:
#         # Skip if filtering by atom type and this one isn't selected
#         if atom_type and atype != atom_type:
#             continue
        
#         # Get sorting indices
#         indices = np.argsort(pos_arrays[atype][:, direction_idx])

#         # Apply sorting
#         sorted_pos_arrays[atype] = pos_arrays[atype][indices]
#         sorted_magmom_arrays['x'][atype] = magmom_arrays['x'][atype][indices]
        
#         if 'y' in mag_moments:
#             sorted_magmom_arrays['y'][atype] = magmom_arrays['y'][atype][indices]
#         if 'z' in mag_moments:
#             sorted_magmom_arrays['z'][atype] = magmom_arrays['z'][atype][indices]

#     return sorted_pos_arrays, sorted_magmom_arrays

# #label position function for atomic positions with atomic type from POSCAR reading funciton:
#     # Create labeled atomic positions
#     # labeled_positions = []
#     # start_idx = 0
#     # for atom_type, count in zip(atom_types, atom_counts):
#     #     for i in range(start_idx, start_idx + count):
#     #         labeled_positions.append((atom_type, *positions[i]))  # Tuple: (Atom Label, x, y, z)
#     #     start_idx += count

# ## OTHER FUNCTIONS ##
# ## GENERATE BAND STRUCTURE PLOTS FOR TO COMPARE EACH WANNIER90 BAND STRUCTURE ##
# def create_plots(dft_bands, wann_kpts, wann_bands, labels, positions, save_dir, Ef):
    
#     # # Create a plot for the DFT band structure
#     # plt.figure()
    
#     # for band in dft_bands:
#     #     plt.plot(band[:,0], band[:,1] - Ef, color='black')
    
#     # # Save the first figure with only the DFT bands
#     # plt.title("DFT Band Structure")
#     # plt.xlabel("K-points")
#     # plt.ylabel("Energy - E_F (eV)")
#     # plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
#     # plt.xlim(min(dft_bands[0,:,0]), max(dft_bands[0,:,0]))
#     # plt.ylim(-4, 4)
#     # plt.savefig(os.path.join(save_dir, 'dft_bands.png'))
#     # plt.close()

#     # Add each Wannier90 band one by one
#     for i, band in enumerate(wann_bands):
#         plt.figure()
#         for band_dft in dft_bands:
#             plt.plot(band_dft[:,0], band_dft[:,1] - Ef, color='black', linewidth=2)  # Plot DFT band
        
#         # Plot the current Wannier90 band
#         plt.plot(wann_kpts, band[:,1] - Ef, color='red', linestyle='--', linewidth=2)  # Plot Wannier90 band
#         plt.plot([], [], color='black', label='DFT', linewidth=3,linestyle='solid')  # dummy line for legend
#         plt.plot([], [], color='red', label='w90', linewidth=3,linestyle='dashed')  # dummy line for legend
        
#         # Add the Wannier90 band index as the title
#         plt.title(f"Wannier90 Band Index: {i+1}")
#         plt.ylabel("E - E_F (eV)")
#         plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
#         plt.xlim(min(wann_kpts), max(wann_kpts))
#         plt.ylim(-4, 4)
#         plt.xticks(positions, labels)
#         plt.legend(loc='upper right')
    
#         for position in positions:
#             plt.axvline(x=position, color='gray', linewidth=2)  # Example vertical line at position
        
#         # Save each figure
#         plt.savefig(os.path.join(save_dir, f'wannier90_band_{i+1:04d}.png'))
#         plt.close()

# def create_animation(save_dir, output_file):
#     image_files = sorted([os.path.join(save_dir, img) for img in os.listdir(save_dir) if img.endswith(".png")])

#     # Set up the figure
#     fig, ax = plt.subplots()
    
#     # This function will be used to update the figure for each frame of the animation
#     def update_frame(frame):
#         img = mpimg.imread(image_files[frame])
#         ax.imshow(img)
#         ax.axis('off')  # Hide axes
    
#     # Create the animation
#     clip = animation.FuncAnimation(fig, update_frame, frames=len(image_files), interval=500, repeat=False)
    
#     # Save the animation (you can change to mp4 or gif)
#     clip.save(output_file, writer='imagemagick')
    
# def common_plot_commonds():
    
#     return



# # def main():
# #     # # Ensure proper usage
# #     # if len(sys.argv) != 4:
# #     #     print("Usage: bandproj fermi_level /path/to/wannband/files")
# #     #     sys.exit(1)
# #     Ef = 6.3902
# #     # fermi_level = sys.arv[1]
# #     # wann_dir = sys.argv[2]
# #     #dft_dir = sys.argv[3]
# #     wann_dir='/home/gmpantano/RuO2/bulk/test_w90/without_RuS/3_wann'
    
# #     # Define filenames (adjust as needed)
# #     #wann_file = os.path.join(wann_dir, 'wannier90_band.dat')
        
# #     wann_kpoints, wann_bands, labels, positions = read_wannband(wann_dir)

# #     plt.figure()
# #     # Initialize lists to store all band data
# #     all_x = []
# #     all_y = []
# #     all_s = []  # Size of scatter points
# #     all_c = []  # Color values

# #     # Loop through each band and collect the data
# #     for n, bands in enumerate(wann_bands):
# #         print(n)
# #         all_x.extend(bands[:, 0])
# #         all_y.extend(bands[:, 1] - Ef)
# #         all_s.extend(bands[:, 2])  # Size of points
# #         all_c.extend(bands[:, 2])  # Color values

# #     # Convert to NumPy arrays
# #     all_x = np.array(all_x)
# #     all_y = np.array(all_y)
# #     all_s = np.array(all_s)
# #     all_c = np.array(all_c)

# #     # Now create a single scatter plot
# #     scatter = plt.scatter(all_x, all_y, s=all_s, c=all_c, cmap='bone_r', alpha=1)

# #     # Add colorbar
# #     plt.colorbar(scatter, label='Weight')
# #     plt.clim(0, 1)

# #     # Label axes and add title
# #     plt.xticks(positions, labels)
# #     plt.ylabel('E-Ef (eV)')
# #     plt.title('Scatter Plot with Variable Point Sizes and Colors')

# #     # print(wann_bands.shape)
# #     # for n, bands in enumerate(wann_bands):
# #     #     print(n)
# #     #     #plt.plot(band_dft[:,0], band_dft[:,1] - Ef, color='black', linewidth=2)  # Plot DFT band
# #     #                 # Create a colormap based on the weights (for color representation)
# #     #     scatter = plt.scatter(bands[:,0], bands[:,1]-Ef, s=bands[:,2], c=bands[:,2], cmap='bone_r', alpha=1)
# #     #     #scatter = plt.scatter(bands[:,0], bands[:,1]-Ef, c=bands[:,2], cmap='viridis', alpha=1)

# #     # # Add colorbar to indicate the weight scale
# #     # plt.colorbar(scatter, label='Weight')
# #     # plt.clim(0,1)

# #     # # Label the axes and give the plot a title
# #     # #plt.ylim(-2, 2)
# #     # plt.xticks(positions, labels)
    
# #     # #plt.xlabel('X-axis')
# #     # plt.ylabel('E-Ef (eV)')
    
# #     # plt.title('Scatter Plot with Variable Point Sizes and Colors')
            
# #         # # Plot the current Wannier90 band
# #         # plt.plot(wann_kpts, band[:,1] - Ef, color='red', linestyle='--', linewidth=2)  # Plot Wannier90 band
# #         # plt.plot([], [], color='black', label='DFT', linewidth=3,linestyle='solid')  # dummy line for legend
# #         # plt.plot([], [], color='red', label='w90', linewidth=3,linestyle='dashed')  # dummy line for legend
        
# #         # # Add the Wannier90 band index as the title
# #         # plt.title(f"Wannier90 Band Index: {i+1}")
# #         # plt.ylabel("E - E_F (eV)")
# #         # plt.axhline(y=0, linewidth=0.75, color='k', alpha=0.5)  # Fermi level
# #         # plt.xlim(min(wann_kpts), max(wann_kpts))
# #         # plt.ylim(-4, 4)
# #         # plt.xticks(positions, labels)
# #         # plt.legend(loc='upper right')
    
# #         # for position in positions:
# #         #     plt.axvline(x=position, color='gray', linewidth=2)  # Example vertical line at position
        
# #     # Save each figure
# #     plt.savefig('proj_noRuS_32.png')
# #     plt.close()

# # if __name__ == "__main__":
# #     main()
