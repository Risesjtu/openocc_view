# OpenOccupancy Ground Truth Visualization

此目录包含用于可视化 OpenOccupancy 数据集真值的脚本。

## 文件说明

- `visualize_gt.py`: 主要的可视化脚本
- `run_visualize_gt.sh`: 便捷的bash运行脚本
- `outputs/`: 可视化结果保存目录
- `README.md`: 本说明文档

## 环境要求

确保已安装以下依赖：
- mayavi
- numpy
- conda环境：OpenOccupancy

## 使用方法

### 方法1: 使用bash脚本（推荐）

```bash
# 给脚本添加执行权限
chmod +x run_visualize_gt.sh

# 可视化第一个可用的场景和帧（使用默认参数）
./run_visualize_gt.sh

# 指定场景token
./run_visualize_gt.sh --scene-token scene_0053e9c440a94c1b84bd9c4223efc4b0

# 指定场景和lidar token
./run_visualize_gt.sh --scene-token scene_0053e9c440a94c1b84bd9c4223efc4b0 --lidar-token 0165014f107340089e1d6695ddf284bd

# 指定视角（可选: default, top, front, side）
./run_visualize_gt.sh --view-angle top

# 指定体素大小
./run_visualize_gt.sh --voxel-size 0.5
```

### 方法2: 直接使用Python脚本

```bash
# 激活conda环境
conda activate OpenOccupancy

# 设置PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/home/gdp/code/OpenOccupancy"

# 运行脚本
python visualize_gt.py --help  # 查看所有参数

# 基本使用
python visualize_gt.py

# 指定参数
python visualize_gt.py \
    --scene-token scene_0053e9c440a94c1b84bd9c4223efc4b0 \
    --lidar-token 0165014f107340089e1d6695ddf284bd \
    --view-angle default \
    --voxel-size 0.4
```

## 参数说明

- `--data-root`: nuScenes-Occupancy数据集根目录（默认: /home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy）
- `--scene-token`: 要可视化的场景token（如不指定，使用第一个可用场景）
- `--lidar-token`: 要可视化的lidar帧token（如不指定，使用场景中的第一帧）
- `--voxel-size`: 体素立方体的大小（默认: 0.4）
- `--view-angle`: 相机视角，可选: default, top, front, side（默认: default）
- `--save-dir`: 可视化结果保存目录（默认: ./outputs）
- `--show`: 显示交互式可视化（需要显示器支持）

## 输出

可视化结果将保存为PNG图片，文件名格式为：
```
{scene_token}_{lidar_token}_{view_angle}.png
```

例如：
```
scene_0053e9c440a94c1b84bd9c4223efc4b0_0165014f107340089e1d6695ddf284bd_default.png
```

## 语义类别颜色映射

可视化使用以下17个语义类别的颜色映射：

| ID | 类别 | 颜色 |
|----|------|------|
| 0 | noise | Black |
| 1 | barrier | Slategrey |
| 2 | bicycle | Crimson |
| 3 | bus | Orangered |
| 4 | car | Orange |
| 5 | construction vehicle | Darksalmon |
| 6 | motorcycle | Red |
| 7 | pedestrian | Blue |
| 8 | traffic cone | Darkslategrey |
| 9 | trailer | Darkorange |
| 10 | truck | Tomato |
| 11 | driveable surface | nuTonomy green |
| 12 | other flat | flat other |
| 13 | sidewalk | sidewalk |
| 14 | terrain | terrain |
| 15 | manmade | Burlywood |
| 16 | vegetation | Green |

## 示例

### 示例1: 快速可视化第一帧
```bash
./run_visualize_gt.sh
```

### 示例2: 可视化特定场景的特定帧，使用顶视图
```bash
./run_visualize_gt.sh \
    --scene-token scene_0053e9c440a94c1b84bd9c4223efc4b0 \
    --lidar-token 0165014f107340089e1d6695ddf284bd \
    --view-angle top
```

### 示例3: 生成多个视角的可视化
```bash
for view in default top front side; do
    ./run_visualize_gt.sh --view-angle $view
done
```

## 数据集结构

nuScenes-Occupancy数据集的结构：
```
nuScenes-Occupancy/
├── scene_{scene_token}/
│   └── occupancy/
│       ├── {lidar_token1}.npy
│       ├── {lidar_token2}.npy
│       └── ...
```

每个.npy文件包含一个numpy数组，形状为(N, 4)，其中：
- 列0-2: x, y, z坐标（体素索引）
- 列3: 语义类别ID（0-16）

## 故障排除

### 1. 找不到mayavi模块
```bash
conda activate OpenOccupancy
pip install mayavi
# 或者
conda install -c conda-forge mayavi
```

### 2. 显示相关错误
如果遇到显示相关的错误，确保：
- 使用`--save-dir`参数保存图片而不是显示
- 不要使用`--show`参数

### 3. 找不到数据文件
检查数据集路径是否正确：
```bash
ls /home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy
```

## 参考

基于OpenOccupancy官方可视化工具：
- `tools/misc/visualizer.py`
- `projects/occ_plugin/core/visualizer/show_occ.py`
