# KITTI bin文件到PCD文件转换器使用指南

本指南将帮助您使用提供的工具将KITTI格式的bin点云文件转换为PCD格式文件，并将其打包为可执行的exe程序。

## 功能概述

该工具支持以下功能：

- ✅ 转换单个bin文件为pcd文件
- ✅ 批量转换整个文件夹中的所有bin文件
- ✅ 自定义pcd文件的保存路径
- ✅ 可选是否包含点云的强度信息
- ✅ 可以打包成独立的exe程序，无需安装Python环境即可运行

## 方法一：直接使用Python脚本（适合有Python环境的用户）

### 前提条件

- 已安装Python 3.6或更高版本
- 已安装必要的Python库：`open3d`, `numpy`, `tqdm`

### 安装依赖

```bash
pip install open3d numpy tqdm
```

### 使用命令行转换

#### 转换单个文件

```bash
python bin_to_pcd_converter.py "path/to/your/file.bin" -o "path/to/save/output.pcd"
```

#### 批量转换文件夹

```bash
python bin_to_pcd_converter.py "path/to/your/bin/folder" -o "path/to/save/pcd/folder"
```

#### 可选参数

- `-o` 或 `--output_path`：指定输出文件或文件夹路径
- `--no-intensity`：不包含强度信息

## 方法二：创建独立的exe程序（适合无Python环境的用户）

### 步骤1：运行打包脚本

在命令提示符或PowerShell中执行以下命令：

```bash
python setup_exe.py
```

这个脚本会：

1. 检查并安装必要的依赖库（PyInstaller, open3d, numpy, tqdm）
2. 使用PyInstaller将 `bin_to_pcd_converter.py`打包成单个可执行文件
3. 创建一个方便使用的批处理文件 `run_converter.bat`
4. 生成详细的说明文档

### 步骤2：使用生成的exe程序

打包完成后，您可以在 `dist`目录中找到：

- `bin_to_pcd_converter.exe`：主程序文件
- `run_converter.bat`：方便使用的批处理文件

#### 方式A：使用批处理文件（推荐）

1. 双击运行 `run_converter.bat`
2. 根据菜单提示选择操作：
   - 输入 `1`：转换单个bin文件
   - 输入 `2`：转换整个文件夹中的bin文件
   - 输入 `0`：退出程序
3. 按照提示输入相应的文件路径或文件夹路径

#### 方式B：使用命令行

您也可以直接在命令行中使用生成的exe文件：

```bash
# 转换单个文件
bin_to_pcd_converter.exe "path/to/input.bin" -o "path/to/output.pcd"

# 批量转换文件夹
bin_to_pcd_converter.exe "path/to/bin/folder" -o "path/to/output/folder"

# 不包含强度信息
bin_to_pcd_converter.exe "path/to/input.bin" --no-intensity
```

## 技术细节

### KITTI bin文件格式

KITTI数据集的点云bin文件是二进制格式，每个点通常包含4个float32类型的值：

- x, y, z：点的三维坐标
- intensity：点的反射强度值

### PCD文件格式

PCD (Point Cloud Data) 是一种常见的点云数据存储格式，支持各种点云属性，包括坐标、颜色、强度等。

### 程序工作流程

1. 读取KITTI bin文件中的二进制数据
2. 将数据解析为点云坐标和强度信息
3. 创建Open3D点云对象并设置点的坐标和颜色
4. 将点云对象保存为PCD格式文件

## 常见问题解决

### 1. 缺少依赖库

如果运行脚本时出现缺少库的错误，请确保已安装所有必要的依赖：

```bash
pip install open3d numpy tqdm pyinstaller
```

### 2. 打包过程中出现Open3D相关错误

如果在打包过程中出现与Open3D相关的错误，可能需要手动指定Open3D库的路径。

### 3. 转换大文件时速度较慢

对于大型点云文件，转换过程可能需要一定时间，请耐心等待。批量转换时会显示进度条。

## 示例

假设有一个名为 `000000.bin`的KITTI点云文件，以下是转换示例：

#### 转换单个文件

```bash
# Python脚本方式
python bin_to_pcd_converter.py "data/000000.bin" -o "output/000000.pcd"

# EXE方式
bin_to_pcd_converter.exe "data/000000.bin" -o "output/000000.pcd"
```

#### 批量转换文件夹

```bash
# Python脚本方式
python bin_to_pcd_converter.py "data/bin_files" -o "output/pcd_files"

# EXE方式
bin_to_pcd_converter.exe "data/bin_files" -o "output/pcd_files"
```

## 注意事项

1. 程序需要处理的bin文件应该是标准的KITTI格式点云数据
2. 转换后的PCD文件可以用CloudCompare、MeshLab等点云查看软件打开
3. 如果您需要在其他计算机上运行exe程序，只需复制 `dist`目录下的所有文件即可

祝您使用愉快！
