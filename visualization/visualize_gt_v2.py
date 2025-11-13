"""
Improved visualization for OpenOccupancy ground truth
Handles the actual coordinate system correctly: X[0-39], Y[0-511], Z[0-511]
"""
import os
import argparse
import numpy as np

# Set environment for offscreen rendering
os.environ['ETS_TOOLKIT'] = 'null'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

from mayavi import mlab
mlab.options.offscreen = True

# Color mapping for 17 semantic classes (RGB values 0-255)
classname_to_color = {
    0: [0, 0, 0],           # noise - black
    1: [112, 128, 144],     # barrier - slategrey
    2: [220, 20, 60],       # bicycle - crimson
    3: [255, 127, 80],      # bus - coral
    4: [255, 158, 0],       # car - orange
    5: [233, 150, 70],      # construction - darksalmon
    6: [255, 61, 99],       # motorcycle - red
    7: [0, 0, 230],         # pedestrian - blue
    8: [47, 79, 79],        # traffic cone - darkslategrey
    9: [255, 140, 0],       # trailer - darkorange
    10: [255, 99, 71],      # truck - tomato
    11: [0, 207, 191],      # driveable_surface - turquoise
    12: [175, 0, 75],       # other flat - dark magenta
    13: [75, 0, 75],        # sidewalk - dark purple
    14: [112, 180, 60],     # terrain - yellowgreen
    15: [222, 184, 135],    # manmade - burlywood
    16: [0, 175, 0],        # vegetation - green
}


def apply_custom_colormap(plt_plot):
    """Apply custom colormap to the plot"""
    # Create full colormap array (256 entries)
    colormap = np.zeros((256, 4), dtype=np.uint8)
    colormap[:, 3] = 255  # Alpha channel
    
    # Set colors for known classes
    for class_id, rgb in classname_to_color.items():
        if class_id < 256:
            colormap[class_id, :3] = rgb
    
    plt_plot.module_manager.scalar_lut_manager.lut.table = colormap


def load_occupancy_gt(npy_path):
    """Load occupancy ground truth from .npy file"""
    if not os.path.exists(npy_path):
        raise FileNotFoundError(f"Ground truth file not found: {npy_path}")
    
    voxels = np.load(npy_path)
    print(f"\n=== Data Information ===")
    print(f"File: {npy_path}")
    print(f"Shape: {voxels.shape}")
    print(f"Number of voxels: {len(voxels):,}")
    
    if len(voxels) > 0:
        print(f"\nCoordinate ranges:")
        print(f"  X: [{voxels[:, 0].min():.1f}, {voxels[:, 0].max():.1f}]")
        print(f"  Y: [{voxels[:, 1].min():.1f}, {voxels[:, 1].max():.1f}]")
        print(f"  Z: [{voxels[:, 2].min():.1f}, {voxels[:, 2].max():.1f}]")
        
        classes = np.unique(voxels[:, 3].astype(int))
        print(f"\nSemantic classes present: {classes.tolist()}")
        
        # Show class distribution
        classes, counts = np.unique(voxels[:, 3].astype(int), return_counts=True)
        print(f"\nClass distribution:")
        for cls, cnt in zip(classes, counts):
            print(f"  Class {cls:2d}: {cnt:6,} voxels ({cnt/len(voxels)*100:5.2f}%)")
    
    return voxels


def visualize_occupancy(voxels, voxel_size=1.0, save_path=None, view_angle='default'):
    """
    Visualize occupancy voxels
    
    Args:
        voxels: (N, 4) array where columns are [x, y, z, semantic_class]
        voxel_size: size of voxel cubes
        save_path: path to save figure
        view_angle: camera view ('default', 'top', 'front', 'side', 'birds_eye')
    """
    print(f"\n=== Visualization Settings ===")
    print(f"View angle: {view_angle}")
    print(f"Voxel size: {voxel_size}")
    print(f"Output: {save_path if save_path else 'interactive'}")
    
    # Create figure with dark background for better contrast
    figure = mlab.figure(size=(1600, 1200), bgcolor=(0.05, 0.05, 0.05))
    scene = figure.scene
    
    # Extract coordinates and labels
    x, y, z, labels = voxels[:, 0], voxels[:, 1], voxels[:, 2], voxels[:, 3]
    
    print(f"\nRendering {len(voxels):,} voxels...")
    
    # Plot voxels
    plt_plot = mlab.points3d(
        x, y, z, labels,
        colormap="viridis",
        scale_factor=voxel_size * 0.98,  # Slightly smaller to show gaps
        mode="cube",
        opacity=1.0,
        vmin=0,
        vmax=16,
    )
    
    # Apply custom colormap
    apply_custom_colormap(plt_plot)
    
    # Calculate center for focal point
    center_x = (x.min() + x.max()) / 2
    center_y = (y.min() + y.max()) / 2
    center_z = (z.min() + z.max()) / 2
    
    # Set camera position based on view angle
    # Note: The coordinate system is X[0-39], Y[0-511], Z[0-511]
    # X is height (vertical), Y and Z are horizontal plane
    
    if view_angle == 'top':
        # Looking down from above
        scene.camera.position = [center_x + 200, center_y, center_z]
        scene.camera.focal_point = [center_x, center_y, center_z]
        scene.camera.view_up = [0, 0, 1]
        
    elif view_angle == 'front':
        # Looking from Y direction
        scene.camera.position = [center_x, center_y - 400, center_z]
        scene.camera.focal_point = [center_x, center_y, center_z]
        scene.camera.view_up = [1, 0, 0]
        
    elif view_angle == 'side':
        # Looking from Z direction
        scene.camera.position = [center_x, center_y, center_z + 400]
        scene.camera.focal_point = [center_x, center_y, center_z]
        scene.camera.view_up = [1, 0, 0]
        
    elif view_angle == 'birds_eye':
        # Bird's eye view - looking down
        scene.camera.position = [center_x + 300, center_y, center_z]
        scene.camera.focal_point = [center_x, center_y, center_z]
        scene.camera.view_up = [0, 0, 1]
        scene.camera.view_angle = 40.0
        
    else:  # default - oblique view
        # Good oblique angle showing the 3D structure
        scene.camera.position = [center_x + 250, center_y - 250, center_z + 250]
        scene.camera.focal_point = [center_x, center_y, center_z]
        scene.camera.view_up = [1, 0, 0]
        scene.camera.view_angle = 35.0
    
    scene.camera.compute_view_plane_normal()
    scene.render()
    
    # Save or show
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        print(f"\nSaving figure...")
        mlab.savefig(filename=save_path, size=(1600, 1200))
        print(f"✓ Saved to: {save_path}")
    else:
        mlab.show()
    
    mlab.close(figure)


def main():
    parser = argparse.ArgumentParser(description='Visualize OpenOccupancy GT (Improved)')
    parser.add_argument('--data-root', type=str,
                        default='/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy',
                        help='Root directory of nuScenes-Occupancy dataset')
    parser.add_argument('--scene-token', type=str, default=None,
                        help='Scene token (if None, use first available)')
    parser.add_argument('--lidar-token', type=str, default=None,
                        help='Lidar token (if None, use first available)')
    parser.add_argument('--voxel-size', type=float, default=1.0,
                        help='Voxel visualization size')
    parser.add_argument('--view-angle', type=str, default='default',
                        choices=['default', 'top', 'front', 'side', 'birds_eye'],
                        help='Camera view angle')
    parser.add_argument('--save-dir', type=str,
                        default='/home/gdp/code/OpenOccupancy/visualization/outputs',
                        help='Directory to save results')
    parser.add_argument('--all-views', action='store_true',
                        help='Generate all view angles')
    
    args = parser.parse_args()
    
    # Find scene
    if args.scene_token is None:
        scenes = sorted([d for d in os.listdir(args.data_root) 
                        if os.path.isdir(os.path.join(args.data_root, d)) 
                        and d.startswith('scene_')])
        if len(scenes) == 0:
            print("ERROR: No scenes found!")
            return
        args.scene_token = scenes[0]
        print(f"Using first scene: {args.scene_token}")
    
    # Construct occupancy directory path
    scene_dir = os.path.join(args.data_root, args.scene_token)
    occ_dir = os.path.join(scene_dir, 'occupancy')
    
    if not os.path.exists(occ_dir):
        print(f"ERROR: Occupancy directory not found: {occ_dir}")
        return
    
    # Find lidar token
    if args.lidar_token is None:
        npy_files = sorted([f for f in os.listdir(occ_dir) if f.endswith('.npy')])
        if len(npy_files) == 0:
            print(f"ERROR: No .npy files found in {occ_dir}")
            return
        args.lidar_token = npy_files[0].replace('.npy', '')
        print(f"Using first lidar token: {args.lidar_token}")
    
    # Load data
    npy_path = os.path.join(occ_dir, f'{args.lidar_token}.npy')
    voxels = load_occupancy_gt(npy_path)
    
    # Visualize
    if args.all_views:
        views = ['default', 'top', 'front', 'side', 'birds_eye']
        print(f"\n=== Generating {len(views)} views ===")
        for view in views:
            save_path = os.path.join(
                args.save_dir,
                f'{args.scene_token}_{args.lidar_token}_{view}.png'
            )
            print(f"\n--- View: {view} ---")
            visualize_occupancy(voxels, voxel_size=args.voxel_size,
                              save_path=save_path, view_angle=view)
    else:
        save_path = os.path.join(
            args.save_dir,
            f'{args.scene_token}_{args.lidar_token}_{args.view_angle}.png'
        )
        visualize_occupancy(voxels, voxel_size=args.voxel_size,
                          save_path=save_path, view_angle=args.view_angle)
    
    print("\n✓ Done!")


if __name__ == '__main__':
    main()
