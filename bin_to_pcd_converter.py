import os
import numpy as np
import open3d as o3d
import argparse
import sys
from tqdm import tqdm


def bin_to_pcd(bin_file_path, pcd_file_path=None, intensity=True):
    """将单个bin文件转换为pcd文件
    
    Args:
        bin_file_path (str): 输入的bin文件路径
        pcd_file_path (str, optional): 输出的pcd文件路径，如果为None则在原目录下生成同名pcd文件
        intensity (bool): 是否包含强度信息
    """
    # 读取bin文件数据
    scan_data = np.fromfile(bin_file_path, dtype=np.float32)
    
    # 检查数据维度，KITTI点云通常是4维(x, y, z, intensity)
    if len(scan_data) % 4 == 0:
        points = scan_data.reshape(-1, 4)
        xyz = points[:, :3]
        if intensity:
            # 保留强度信息作为颜色通道
            # 标准化强度值到0-1范围
            intensity_values = points[:, 3]
            if intensity_values.max() > 0:
                intensity_values = intensity_values / intensity_values.max()
            colors = np.stack([intensity_values, intensity_values, intensity_values], axis=1)
        else:
            colors = None
    else:
        # 假设是3维数据
        points = scan_data.reshape(-1, 3)
        xyz = points
        colors = None
    
    # 创建Open3D点云对象
    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(xyz)
    
    # 添加颜色信息（如果可用）
    if colors is not None:
        pcd.colors = o3d.utility.Vector3dVector(colors)
    
    # 确定输出文件路径
    if pcd_file_path is None:
        pcd_file_path = os.path.splitext(bin_file_path)[0] + '.pcd'
    
    # 确保输出目录存在
    output_dir = os.path.dirname(pcd_file_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 保存为pcd文件
    o3d.io.write_point_cloud(pcd_file_path, pcd)
    
    return pcd_file_path


def batch_convert(bin_dir_path, output_dir_path=None, intensity=True):
    """批量转换文件夹中的所有bin文件
    
    Args:
        bin_dir_path (str): 包含bin文件的文件夹路径
        output_dir_path (str, optional): 输出pcd文件的文件夹路径，如果为None则在原目录下生成pcd文件
        intensity (bool): 是否包含强度信息
    """
    # 检查输入文件夹是否存在
    if not os.path.exists(bin_dir_path):
        raise FileNotFoundError(f"输入文件夹不存在: {bin_dir_path}")
    
    # 确定输出文件夹路径
    if output_dir_path is None:
        output_dir_path = bin_dir_path
    else:
        # 确保输出文件夹存在
        if not os.path.exists(output_dir_path):
            os.makedirs(output_dir_path)
    
    # 获取文件夹中的所有bin文件
    bin_files = [f for f in os.listdir(bin_dir_path) if f.lower().endswith('.bin')]
    
    if not bin_files:
        print(f"在{bin_dir_path}中未找到bin文件")
        return
    
    print(f"找到{len(bin_files)}个bin文件，开始转换...")
    
    # 遍历所有bin文件并进行转换
    for bin_file in tqdm(bin_files, desc="转换进度"):
        bin_file_path = os.path.join(bin_dir_path, bin_file)
        pcd_file_name = os.path.splitext(bin_file)[0] + '.pcd'
        pcd_file_path = os.path.join(output_dir_path, pcd_file_name)
        
        try:
            bin_to_pcd(bin_file_path, pcd_file_path, intensity)
        except Exception as e:
            print(f"转换文件{bin_file}时出错: {str(e)}")
    
    print(f"转换完成，共成功转换{len(bin_files)}个文件，保存到{output_dir_path}")


if __name__ == '__main__':
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='KITTI bin文件转换为PCD文件')
    parser.add_argument('input_path', help='输入的bin文件路径或包含bin文件的文件夹路径')
    parser.add_argument('-o', '--output_path', help='输出的pcd文件路径或保存pcd文件的文件夹路径', default=None)
    parser.add_argument('--no-intensity', action='store_true', help='不包含强度信息')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    input_path = args.input_path
    output_path = args.output_path
    intensity = not args.no_intensity
    
    try:
        # 检查输入路径是否存在
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"输入路径不存在: {input_path}")
        
        # 判断输入是文件还是文件夹
        if os.path.isfile(input_path):
            # 单个文件转换
            if not input_path.lower().endswith('.bin'):
                raise ValueError(f"输入文件不是bin文件: {input_path}")
            
            print(f"正在转换单个文件: {input_path}")
            pcd_file_path = bin_to_pcd(input_path, output_path, intensity)
            print(f"文件转换完成，保存为: {pcd_file_path}")
        else:
            # 文件夹批量转换
            batch_convert(input_path, output_path, intensity)
    except Exception as e:
        print(f"转换过程中发生错误: {str(e)}")
        sys.exit(1)