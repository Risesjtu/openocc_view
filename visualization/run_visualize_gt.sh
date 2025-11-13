#!/bin/bash

# Activate conda environment
source ~/miniconda3/etc/profile.d/conda.sh
conda activate OpenOccupancy

# Set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/home/gdp/code/OpenOccupancy"

# Default parameters
DATA_ROOT="/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy"
SAVE_DIR="/home/gdp/code/OpenOccupancy/visualization/outputs"
VIEW_ANGLE="default"
VOXEL_SIZE=0.4

# Parse arguments
SCENE_TOKEN=""
LIDAR_TOKEN=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --scene-token)
            SCENE_TOKEN="$2"
            shift 2
            ;;
        --lidar-token)
            LIDAR_TOKEN="$2"
            shift 2
            ;;
        --view-angle)
            VIEW_ANGLE="$2"
            shift 2
            ;;
        --voxel-size)
            VOXEL_SIZE="$2"
            shift 2
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Build command
CMD="python /home/gdp/code/OpenOccupancy/visualization/visualize_gt.py \
    --data-root $DATA_ROOT \
    --save-dir $SAVE_DIR \
    --view-angle $VIEW_ANGLE \
    --voxel-size $VOXEL_SIZE"

if [ -n "$SCENE_TOKEN" ]; then
    CMD="$CMD --scene-token $SCENE_TOKEN"
fi

if [ -n "$LIDAR_TOKEN" ]; then
    CMD="$CMD --lidar-token $LIDAR_TOKEN"
fi

echo "Running visualization..."
echo "Command: $CMD"
eval $CMD
