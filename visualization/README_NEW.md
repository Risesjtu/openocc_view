# OpenOccupancy 真值可视化工具

本目录包含用于可视化 OpenOccupancy 数据集真值的脚本和工具。

## 🎯 快速开始

```bash
cd /home/gdp/code/OpenOccupancy/visualization
conda activate OpenOccupancy
python visualize_gt_matplotlib.py --all-views
```

生成的可视化结果在 `outputs/` 目录下。

## 📋 脚本说明

### 1. visualize_gt_matplotlib.py（✅ 推荐）

使用matplotlib进行3D可视化，稳定可靠，适合离屏渲染。

**特点**：
- ✅ 稳定的离屏渲染
- ✅ 彩色语义类别显示
- ✅ 多种视角支持
- ✅ 可调节体素采样数量

**使用示例**：
```bash
# 生成所有视角
python visualize_gt_matplotlib.py --all-views

# 单个视角
python visualize_gt_matplotlib.py --view-angle default

# 指定场景和帧
python visualize_gt_matplotlib.py \
    --scene-token scene_0053e9c440a94c1b84bd9c4223efc4b0 \
    --lidar-token 0165014f107340089e1d6695ddf284bd \
    --view-angle birds_eye

# 调整体素数量和透明度
python visualize_gt_matplotlib.py \
    --all-views \
    --max-voxels 100000 \
    --voxel-alpha 0.9
```

### 2. visualize_gt_v2.py

使用mayavi进行可视化，渲染质量更高但在无头环境下可能有OpenGL问题。

**使用示例**：
```bash
python visualize_gt_v2.py --all-views
```

### 3. visualize_gt.py

原始mayavi可视化脚本。

## 🎨 可用视角

| 视角 | 说明 | 适用场景 |
|------|------|----------|
| `default` | 斜视角 | 观察整体3D结构 |
| `birds_eye` | 鸟瞰图 | 观察场景布局 |
| `top` | 正俯视 | 查看水平面分布 |
| `front` | 正视图 | 查看前后分布 |
| `side` | 侧视图 | 查看左右分布 |

## 📊 参数说明

### visualize_gt_matplotlib.py 参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--data-root` | str | `/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy` | 数据集根目录 |
| `--scene-token` | str | None | 场景token（不指定则使用第一个） |
| `--lidar-token` | str | None | 激光雷达帧token（不指定则使用第一帧） |
| `--view-angle` | str | default | 视角选择 |
| `--all-views` | flag | False | 生成所有视角 |
| `--max-voxels` | int | 50000 | 最大绘制体素数（性能优化） |
| `--voxel-alpha` | float | 0.8 | 体素透明度（0-1） |
| `--save-dir` | str | `outputs/` | 输出目录 |

## 🎨 语义类别颜色映射

可视化包含17个语义类别：

| ID | 类别 | 颜色 | 典型占比 |
|----|------|------|----------|
| 0 | noise | 黑色 | ~0.5% |
| 1 | barrier | 灰色 | ~0.1% |
| 2 | bicycle | 深红 | 少量 |
| 3 | bus | 珊瑚色 | ~0.5% |
| 4 | car | 橙色 | ~3% |
| 5 | construction | 暗橙 | 少量 |
| 6 | motorcycle | 红色 | 少量 |
| 7 | pedestrian | 蓝色 | ~0.7% |
| 8 | traffic_cone | 暗灰 | 少量 |
| 9 | trailer | 深橙 | ~1.5% |
| 10 | truck | 番茄红 | ~1.3% |
| 11 | **driveable_surface** | 青色 | **~40%** |
| 12 | other_flat | 深品红 | ~1% |
| 13 | **sidewalk** | 深紫 | **~18%** |
| 14 | terrain | 黄绿 | 少量 |
| 15 | **manmade** | 木色 | **~13%** |
| 16 | **vegetation** | 绿色 | **~16%** |

## 📁 输出文件格式

可视化结果保存在 `outputs/` 目录：

```
outputs/
├── scene_{scene_token}_{lidar_token}_default_mpl.png
├── scene_{scene_token}_{lidar_token}_top_mpl.png
├── scene_{scene_token}_{lidar_token}_front_mpl.png
├── scene_{scene_token}_{lidar_token}_side_mpl.png
└── scene_{scene_token}_{lidar_token}_birds_eye_mpl.png
```

## 🔧 工具脚本

- `test_data.py`: 检查数据集是否正确加载，显示数据统计信息
- `check_images.py`: 检查生成的图片是否为空白

**使用示例**：
```bash
# 测试数据加载
python test_data.py

# 检查图片
python check_images.py
```

## 📦 数据格式说明

### 输入数据
- 文件格式: `.npy` (NumPy数组)
- 数组shape: `(N, 4)` 其中N是体素数量
- 列含义: `[x, y, z, semantic_class]`

### 坐标系统
```
X: [0-39]    - 高度方向（垂直，40层）
Y: [0-511]   - 水平方向1（512格）
Z: [0-511]   - 水平方向2（512格）
```

这是一个**扁平的体素网格**：
- 高度(X): 40层，每层约0.4米（总高16米）
- 水平面(Y×Z): 512×512网格，覆盖约200×200米范围

## 🐛 常见问题

### 1. 图片全白/全黑

**问题**: Mayavi的离屏渲染在某些环境下失败

**解决方案**: 使用 `visualize_gt_matplotlib.py` 代替

### 2. 内存不足

**问题**: 体素数量过多导致内存溢出

**解决方案**: 
```bash
# 减少max_voxels参数
python visualize_gt_matplotlib.py --max-voxels 30000
```

### 3. 渲染速度慢

**问题**: 大量体素导致渲染时间长

**解决方案**: 
- 减少 `--max-voxels` 
- 只生成需要的视角，不使用 `--all-views`

### 4. 找不到数据

**问题**: 数据路径不正确

**解决方案**: 
```bash
# 检查数据是否存在
python test_data.py
```

## 📝 示例输出

运行成功后会看到类似输出：

```
=== Data Information ===
File: 0165014f107340089e1d6695ddf284bd.npy
Shape: (312260, 4)
Number of voxels: 312,260

Coordinate ranges:
  X: [0.0, 39.0]
  Y: [0.0, 511.0]
  Z: [0.0, 511.0]

Class distribution:
  Class 11 (driveable_surface): 133,215 voxels (42.66%)
  Class 13 (sidewalk): 57,746 voxels (18.49%)
  ...

✓ All visualizations completed!
```

生成的图片文件大小：
- default视角: ~360KB
- birds_eye视角: ~500KB
- top/front/side: ~100-200KB

## 🚀 性能提示

1. **首次运行**: 可能需要1-2分钟加载数据和库
2. **体素采样**: 默认从31万体素中采样8万个，在质量和速度间平衡
3. **并行生成**: 可以在不同终端同时生成不同场景

## 📖 更多信息

- 数据集路径: `/home/gdp/code/OpenOccupancy/data/nuScenes-Occupancy`
- 场景数量: 850个场景
- 每场景帧数: ~40帧
- Conda环境: OpenOccupancy

## ⚙️ 环境要求

```bash
conda activate OpenOccupancy
# 已安装的包：
# - numpy
# - matplotlib
# - mayavi
# - Pillow
# - xvfbwrapper (可选，用于无头渲染)
```
