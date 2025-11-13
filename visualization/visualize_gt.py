"""
Visualize ground truth occupancy data from nuScenes-Occupancy dataset
"""
import os
import argparse

# Set environment variable for offscreen rendering before importing mayavi
os.environ['ETS_TOOLKIT'] = 'null'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

import numpy as np
from mayavi import mlab
mlab.options.offscreen = True

# Color mapping for 17 semantic classes (same as official visualizer)
classname_to_color = {  # RGB.
    0: (0, 0, 0),  # Black. noise
    1: (112, 128, 144),  # Slategrey barrier
    2: (220, 20, 60),  # Crimson bicycle
    3: (255, 127, 80),  # Orangered bus
    4: (255, 158, 0),  # Orange car
    5: (233, 150, 70),  # Darksalmon construction
    6: (255, 61, 99),  # Red motorcycle
    7: (0, 0, 230),  # Blue pedestrian
    8: (47, 79, 79),  # Darkslategrey trafficcone
    9: (255, 140, 0),  # Darkorange trailer
    10: (255, 99, 71),  # Tomato truck
    11: (0, 207, 191),  # nuTonomy green driveable_surface
    12: (175, 0, 75),  # flat other
    13: (75, 0, 75),  # sidewalk
    14: (112, 180, 60),  # terrain
    15: (222, 184, 135),  # Burlywood mannade
    16: (0, 175, 0),  # Green vegetation
}

def custom_colormap(plt_plot, colormap=classname_to_color):
    """Apply custom colormap to the plot"""
    ori_colormap = plt_plot.module_manager.scalar_lut_manager.lut.table.to_array()
    for key, value in colormap.items():
        ori_colormap[key, :3] = value
    plt_plot.module_manager.scalar_lut_manager.lut.table = ori_colormap.astype(np.uint8)[:17]


def load_occupancy_gt(npy_path):
    """
    Load occupancy ground truth from .npy file
    Returns: voxels array with shape (N, 4) where columns are [x, y, z, semantic_class]
    """
    if not os.path.exists(npy_path):
        raise FileNotFoundError(f"Ground truth file not found: {npy_path}")
    
    voxels = np.load(npy_path)
    print(f"Loaded occupancy data: {voxels.shape}")
    print(f"Voxel coordinates range: x[{voxels[:, 0].min()}, {voxels[:, 0].max()}], "
          f"y[{voxels[:, 1].min()}, {voxels[:, 1].max()}], "
          f"z[{voxels[:, 2].min()}, {voxels[:, 2].max()}]")
    print(f"Semantic classes: {np.unique(voxels[:, 3].astype(int))}")
    
    return voxels


def visualize_occupancy(voxels, voxel_size=0.4, save_path=None, view_angle='default'):
    """
    Visualize occupancy voxels using Mayavi
    
    Args:
        voxels: array with shape (N, 4) where columns are [x, y, z, semantic_class]
        voxel_size: size of each voxel cube for visualization
        save_path: if provided, save the figure to this path
        view_angle: camera view angle ('default', 'top', 'front', 'side')
    """
    # Create figure
    figure = mlab.figure(size=(1400, 1400), bgcolor=(1, 1, 1))
    scene = figure.scene
    
    # Plot voxels
    plt_plot = mlab.points3d(
        voxels[:, 0],
        voxels[:, 1],
        voxels[:, 2],
        voxels[:, 3],
        colormap="viridis",
        scale_factor=voxel_size - 0.05 * voxel_size,
        mode="cube",
        opacity=1.0,
        vmin=0,
        vmax=16,
    )
    
    # Set camera view angle
    if view_angle == 'top':
        scene.camera.position = [128, 128, 400]
        scene.camera.focal_point = [128, 128, 0]
        scene.camera.view_up = [0, 1, 0]
    elif view_angle == 'front':
        scene.camera.position = [128, 400, 50]
        scene.camera.focal_point = [128, 128, 50]
        scene.camera.view_up = [0, 0, 1]
    elif view_angle == 'side':
        scene.camera.position = [400, 128, 50]
        scene.camera.focal_point = [128, 128, 50]
        scene.camera.view_up = [0, 0, 1]
    else:  # default oblique view
        scene.camera.position = [201.79, 182.06, 199.85]
        scene.camera.focal_point = [124.16, 136.53, 150.34]
        scene.camera.view_angle = 30.0
        scene.camera.view_up = [0.649, -0.410, -0.641]
        scene.camera.clipping_range = [135.93, 433.50]
    
    scene.camera.compute_view_plane_normal()
    scene.render()
    
    # Apply custom colormap
    custom_colormap(plt_plot)
    mlab.draw()
    
    # Save or show
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        mlab.savefig(filename=save_path)
        print(f"Visualization saved to: {save_path}")
    else:
        mlab.show()
    
    mlab.close(figure)


def main():
    parser = argparse.ArgumentParser(description='Visualize OpenOccupancy ground truth')
    parser.add_argument('--data-root', type=str, 
                        default='/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy',
                        help='Root directory of nuScenes-Occupancy dataset')
    parser.add_argument('--scene-token', type=str,
                        default='scene_0053e9c440a94c1b84bd9c4223efc4b0',
                        help='Scene token to visualize')
    parser.add_argument('--lidar-token', type=str,
                        default=None,
                        help='Specific lidar token to visualize (if None, use first available)')
    parser.add_argument('--voxel-size', type=float, default=0.4,
                        help='Size of voxel cubes for visualization')
    parser.add_argument('--view-angle', type=str, default='default',
                        choices=['default', 'top', 'front', 'side'],
                        help='Camera view angle')
    parser.add_argument('--save-dir', type=str,
                        default='/home/gdp/code/OpenOccupancy/visualization/outputs',
                        help='Directory to save visualization results')
    parser.add_argument('--show', action='store_true',
                        help='Show interactive visualization (requires display)')
    
    args = parser.parse_args()
    
    # Construct path to occupancy data
    scene_dir = os.path.join(args.data_root, args.scene_token)
    occ_dir = os.path.join(scene_dir, 'occupancy')
    
    if not os.path.exists(occ_dir):
        print(f"Error: Occupancy directory not found: {occ_dir}")
        return
    
    # Get lidar token
    if args.lidar_token is None:
        # Use first available file
        npy_files = sorted([f for f in os.listdir(occ_dir) if f.endswith('.npy')])
        if len(npy_files) == 0:
            print(f"Error: No .npy files found in {occ_dir}")
            return
        args.lidar_token = npy_files[0].replace('.npy', '')
        print(f"Using first available lidar token: {args.lidar_token}")
    
    # Load occupancy data
    npy_path = os.path.join(occ_dir, f'{args.lidar_token}.npy')
    voxels = load_occupancy_gt(npy_path)
    
    # Visualize
    save_path = None if args.show else os.path.join(
        args.save_dir, 
        f'{args.scene_token}_{args.lidar_token}_{args.view_angle}.png'
    )
    
    print(f"Visualizing occupancy data...")
    print(f"View angle: {args.view_angle}")
    print(f"Voxel size: {args.voxel_size}")
    
    visualize_occupancy(voxels, voxel_size=args.voxel_size, 
                       save_path=save_path, view_angle=args.view_angle)
    
    print("Done!")


if __name__ == '__main__':
    main()
