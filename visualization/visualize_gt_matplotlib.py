"""
Visualize occupancy using matplotlib (more reliable than mayavi for offscreen rendering)
"""
import os
import argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.colors import ListedColormap

# Color mapping for 17 semantic classes (RGB values normalized to 0-1)
classname_to_color = {
    0: (0/255, 0/255, 0/255),           # noise - black
    1: (112/255, 128/255, 144/255),     # barrier - slategrey
    2: (220/255, 20/255, 60/255),       # bicycle - crimson
    3: (255/255, 127/255, 80/255),      # bus - coral
    4: (255/255, 158/255, 0/255),       # car - orange
    5: (233/255, 150/255, 70/255),      # construction - darksalmon
    6: (255/255, 61/255, 99/255),       # motorcycle - red
    7: (0/255, 0/255, 230/255),         # pedestrian - blue
    8: (47/255, 79/255, 79/255),        # traffic cone - darkslategrey
    9: (255/255, 140/255, 0/255),       # trailer - darkorange
    10: (255/255, 99/255, 71/255),      # truck - tomato
    11: (0/255, 207/255, 191/255),      # driveable_surface - turquoise
    12: (175/255, 0/255, 75/255),       # other flat - dark magenta
    13: (75/255, 0/255, 75/255),        # sidewalk - dark purple
    14: (112/255, 180/255, 60/255),     # terrain - yellowgreen
    15: (222/255, 184/255, 135/255),    # manmade - burlywood
    16: (0/255, 175/255, 0/255),        # vegetation - green
}

class_names = {
    0: "noise", 1: "barrier", 2: "bicycle", 3: "bus", 4: "car",
    5: "construction", 6: "motorcycle", 7: "pedestrian", 8: "traffic_cone",
    9: "trailer", 10: "truck", 11: "driveable_surface", 12: "other_flat",
    13: "sidewalk", 14: "terrain", 15: "manmade", 16: "vegetation"
}


def load_occupancy_gt(npy_path):
    """Load occupancy ground truth"""
    if not os.path.exists(npy_path):
        raise FileNotFoundError(f"File not found: {npy_path}")
    
    voxels = np.load(npy_path)
    print(f"\n=== Data Information ===")
    print(f"File: {os.path.basename(npy_path)}")
    print(f"Shape: {voxels.shape}")
    print(f"Number of voxels: {len(voxels):,}")
    
    if len(voxels) > 0:
        print(f"\nCoordinate ranges:")
        print(f"  X: [{voxels[:, 0].min():.1f}, {voxels[:, 0].max():.1f}]")
        print(f"  Y: [{voxels[:, 1].min():.1f}, {voxels[:, 1].max():.1f}]")
        print(f"  Z: [{voxels[:, 2].min():.1f}, {voxels[:, 2].max():.1f}]")
        
        classes, counts = np.unique(voxels[:, 3].astype(int), return_counts=True)
        print(f"\nClass distribution:")
        for cls, cnt in zip(classes, counts):
            cls_name = class_names.get(cls, "unknown")
            print(f"  Class {cls:2d} ({cls_name:18s}): {cnt:6,} voxels ({cnt/len(voxels)*100:5.2f}%)")
    
    return voxels


def visualize_occupancy_matplotlib(voxels, save_path, view_angle='default', 
                                   max_voxels=50000, voxel_alpha=0.8):
    """
    Visualize occupancy using matplotlib 3D scatter plot
    
    Args:
        voxels: (N, 4) array [x, y, z, class]
        save_path: output path
        view_angle: camera view
        max_voxels: maximum number of voxels to plot (for performance)
        voxel_alpha: transparency of voxels
    """
    print(f"\n=== Visualization Settings ===")
    print(f"View angle: {view_angle}")
    print(f"Max voxels to plot: {max_voxels:,}")
    print(f"Voxel alpha: {voxel_alpha}")
    
    # Sample if too many voxels
    if len(voxels) > max_voxels:
        print(f"Sampling {max_voxels:,} from {len(voxels):,} voxels...")
        indices = np.random.choice(len(voxels), max_voxels, replace=False)
        voxels = voxels[indices]
    
    x, y, z, labels = voxels[:, 0], voxels[:, 1], voxels[:, 2], voxels[:, 3].astype(int)
    
    # Get colors for each voxel
    colors = np.array([classname_to_color.get(label, (0.5, 0.5, 0.5)) for label in labels])
    
    # Create figure
    fig = plt.figure(figsize=(16, 12), facecolor='white')
    ax = fig.add_subplot(111, projection='3d', facecolor='white')
    
    # Plot voxels
    print(f"Rendering {len(voxels):,} voxels...")
    scatter = ax.scatter(x, y, z, c=colors, marker='s', s=20, alpha=voxel_alpha, edgecolors='none')
    
    # Set labels
    ax.set_xlabel('X (Height)', fontsize=12, labelpad=10)
    ax.set_ylabel('Y', fontsize=12, labelpad=10)
    ax.set_zlabel('Z', fontsize=12, labelpad=10)
    ax.set_title(f'Occupancy Visualization - {view_angle.upper()} View', 
                 fontsize=14, pad=20)
    
    # Set view angle
    if view_angle == 'top':
        ax.view_init(elev=90, azim=0)
    elif view_angle == 'front':
        ax.view_init(elev=0, azim=0)
    elif view_angle == 'side':
        ax.view_init(elev=0, azim=90)
    elif view_angle == 'birds_eye':
        ax.view_init(elev=60, azim=-45)
    else:  # default
        ax.view_init(elev=20, azim=-60)
    
    # Set equal aspect ratio
    max_range = np.array([x.max()-x.min(), y.max()-y.min(), z.max()-z.min()]).max() / 2.0
    mid_x = (x.max()+x.min()) * 0.5
    mid_y = (y.max()+y.min()) * 0.5
    mid_z = (z.max()+z.min()) * 0.5
    ax.set_xlim(mid_x - max_range, mid_x + max_range)
    ax.set_ylim(mid_y - max_range, mid_y + max_range)
    ax.set_zlim(mid_z - max_range, mid_z + max_range)
    
    # Create legend
    unique_classes = np.unique(labels)
    legend_elements = []
    for cls in sorted(unique_classes):
        if cls in classname_to_color:
            legend_elements.append(
                plt.Line2D([0], [0], marker='s', color='w', 
                          markerfacecolor=classname_to_color[cls],
                          markersize=8, label=f'{cls}: {class_names.get(cls, "unknown")}')
            )
    
    ax.legend(handles=legend_elements, loc='center left', bbox_to_anchor=(1.02, 0.5),
             fontsize=9, framealpha=0.9)
    
    # Save
    plt.tight_layout()
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    print(f"\nSaving to: {save_path}")
    plt.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    print(f"✓ Saved successfully!")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description='Visualize Occupancy GT (matplotlib version)')
    parser.add_argument('--data-root', type=str,
                        default='/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy')
    parser.add_argument('--scene-token', type=str, default=None)
    parser.add_argument('--lidar-token', type=str, default=None)
    parser.add_argument('--view-angle', type=str, default='default',
                        choices=['default', 'top', 'front', 'side', 'birds_eye'])
    parser.add_argument('--save-dir', type=str,
                        default='/home/gdp/code/OpenOccupancy/visualization/outputs')
    parser.add_argument('--max-voxels', type=int, default=50000,
                        help='Maximum voxels to plot (for performance)')
    parser.add_argument('--voxel-alpha', type=float, default=0.8,
                        help='Voxel transparency (0-1)')
    parser.add_argument('--all-views', action='store_true')
    
    args = parser.parse_args()
    
    # Find scene
    if args.scene_token is None:
        scenes = sorted([d for d in os.listdir(args.data_root) 
                        if os.path.isdir(os.path.join(args.data_root, d)) 
                        and d.startswith('scene_')])
        if not scenes:
            print("ERROR: No scenes found!")
            return
        args.scene_token = scenes[0]
        print(f"Using scene: {args.scene_token}")
    
    # Find occupancy file
    occ_dir = os.path.join(args.data_root, args.scene_token, 'occupancy')
    if not os.path.exists(occ_dir):
        print(f"ERROR: Occupancy directory not found: {occ_dir}")
        return
    
    if args.lidar_token is None:
        npy_files = sorted([f for f in os.listdir(occ_dir) if f.endswith('.npy')])
        if not npy_files:
            print(f"ERROR: No .npy files found!")
            return
        args.lidar_token = npy_files[0].replace('.npy', '')
        print(f"Using lidar token: {args.lidar_token}")
    
    # Load data
    npy_path = os.path.join(occ_dir, f'{args.lidar_token}.npy')
    voxels = load_occupancy_gt(npy_path)
    
    # Visualize
    if args.all_views:
        views = ['default', 'top', 'front', 'side', 'birds_eye']
        print(f"\n{'='*60}")
        print(f"Generating {len(views)} views")
        print(f"{'='*60}")
        
        for view in views:
            save_path = os.path.join(args.save_dir, 
                                     f'{args.scene_token}_{args.lidar_token}_{view}_mpl.png')
            print(f"\n--- {view.upper()} VIEW ---")
            visualize_occupancy_matplotlib(voxels, save_path, view, 
                                          args.max_voxels, args.voxel_alpha)
    else:
        save_path = os.path.join(args.save_dir,
                                f'{args.scene_token}_{args.lidar_token}_{args.view_angle}_mpl.png')
        visualize_occupancy_matplotlib(voxels, save_path, args.view_angle,
                                      args.max_voxels, args.voxel_alpha)
    
    print("\n" + "="*60)
    print("✓ All visualizations completed!")
    print("="*60)


if __name__ == '__main__':
    main()
