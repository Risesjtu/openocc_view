"""
Test script to check occupancy data
"""
import os
import numpy as np

# Check if data exists
data_path = '/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy'
print(f'Checking data path: {data_path}')
print(f'Data path exists: {os.path.exists(data_path)}')

if not os.path.exists(data_path):
    print("ERROR: Data path does not exist!")
    exit(1)

# List scenes
scenes = [d for d in os.listdir(data_path) if os.path.isdir(os.path.join(data_path, d)) and d.startswith('scene_')]
print(f'\nNumber of scenes: {len(scenes)}')

if len(scenes) == 0:
    print("ERROR: No scenes found!")
    exit(1)

# Check first scene
scene = scenes[0]
print(f'\nFirst scene: {scene}')
scene_path = os.path.join(data_path, scene, 'occupancy')
print(f'Occupancy path: {scene_path}')
print(f'Occupancy path exists: {os.path.exists(scene_path)}')

if not os.path.exists(scene_path):
    print("ERROR: Occupancy directory does not exist!")
    exit(1)

# List npy files
files = sorted([f for f in os.listdir(scene_path) if f.endswith('.npy')])
print(f'\nNumber of npy files: {len(files)}')

if len(files) == 0:
    print("ERROR: No npy files found!")
    exit(1)

# Load and check first file
npy_file = files[0]
print(f'\nFirst file: {npy_file}')
npy_path = os.path.join(scene_path, npy_file)

data = np.load(npy_path)
print(f'\nData loaded successfully!')
print(f'Data shape: {data.shape}')
print(f'Data dtype: {data.dtype}')
print(f'Number of voxels: {len(data)}')

if len(data) > 0:
    print(f'\nData statistics:')
    print(f'X range: [{data[:, 0].min():.2f}, {data[:, 0].max():.2f}]')
    print(f'Y range: [{data[:, 1].min():.2f}, {data[:, 1].max():.2f}]')
    print(f'Z range: [{data[:, 2].min():.2f}, {data[:, 2].max():.2f}]')
    print(f'Semantic classes: {np.unique(data[:, 3].astype(int))}')
    
    # Count by class
    classes, counts = np.unique(data[:, 3].astype(int), return_counts=True)
    print(f'\nClass distribution:')
    for cls, cnt in zip(classes, counts):
        print(f'  Class {cls}: {cnt} voxels ({cnt/len(data)*100:.2f}%)')
    
    print(f'\nFirst 10 voxels:')
    print(data[:10])
else:
    print("ERROR: No voxels in data!")
