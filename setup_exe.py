import os
import subprocess
import sys
import shutil


def create_exe():
    """使用PyInstaller创建可执行的exe文件"""
    # 检查是否安装了PyInstaller
    try:
        import PyInstaller
        print(f"已安装PyInstaller版本: {PyInstaller.__version__}")
    except ImportError:
        print("未安装PyInstaller，正在尝试安装...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'pyinstaller'])
    
    # 检查是否安装了open3d和numpy
    try:
        import open3d
        import numpy
        print(f"已安装Open3D版本: {open3d.__version__}")
        print(f"已安装NumPy版本: {numpy.__version__}")
    except ImportError:
        print("未安装必要的依赖库，正在尝试安装...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'open3d', 'numpy', 'tqdm'])
    
    # 定义打包参数
    script_name = 'bin_to_pcd_converter.py'
    output_dir = 'dist'
    spec_dir = 'build'
    
    # 确保脚本存在
    if not os.path.exists(script_name):
        print(f"错误: 找不到脚本文件 {script_name}")
        sys.exit(1)
    
    # 清理之前的构建文件
    if os.path.exists(spec_dir):
        print(f"清理之前的构建目录: {spec_dir}")
        shutil.rmtree(spec_dir)
    
    if os.path.exists(output_dir):
        print(f"清理之前的发布目录: {output_dir}")
        shutil.rmtree(output_dir)
    
    # 创建pyinstaller命令
    cmd = [
        sys.executable,
        '-m', 'PyInstaller',
        '--onefile',  # 生成单个可执行文件
        '--windowed',  # 不显示控制台窗口
        '--name', 'bin_to_pcd_converter',  # 可执行文件名称
        '--add-data', f'{os.path.dirname(sys.executable)}\Lib\site-packages\open3d;open3d',  # 添加open3d库
        '--specpath', spec_dir,  # 指定spec文件目录
        script_name  # 要打包的脚本
    ]
    
    # 在Windows上，可能需要特殊处理open3d的DLL文件
    if sys.platform.startswith('win'):
        import open3d as o3d
        o3d_path = os.path.dirname(o3d.__file__)
        # 添加open3d的DLL文件
        cmd.append('--add-binary')
        cmd.append(f'{o3d_path}\*.dll;.')
    
    print(f"正在执行打包命令: {' '.join(cmd)}")
    
    try:
        # 执行pyinstaller命令
        subprocess.check_call(cmd)
        
        # 检查是否成功生成了exe文件
        exe_path = os.path.join(output_dir, 'bin_to_pcd_converter.exe' if sys.platform.startswith('win') else 'bin_to_pcd_converter')
        if os.path.exists(exe_path):
            print(f"\n成功创建可执行文件: {exe_path}")
            
            # 复制示例批处理文件
            create_batch_file(exe_path)
        else:
            print("创建可执行文件失败")
            sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"打包过程中出错: {e}")
        sys.exit(1)


def create_batch_file(exe_path):
    """创建一个批处理文件，方便用户使用"""
    # 获取exe文件的目录
    exe_dir = os.path.dirname(exe_path)
    
    # 创建批处理文件内容
    batch_content = '''@echo off
cls
echo KITTI bin文件到PCD文件转换器

:menu
echo. 
echo ==============================================
echo 请选择操作:
echo 1. 转换单个bin文件
echo 2. 转换整个文件夹中的bin文件
echo 0. 退出
===============================================
set /p choice=请输入选择 (1/2/0): 

if %choice%==1 goto single_file
if %choice%==2 goto batch_folder
if %choice%==0 goto exit

echo 无效的选择，请重新输入
pause
goto menu

single_file:
echo. 
echo 转换单个bin文件
set /p bin_file=请输入bin文件路径: 
set /p pcd_file=请输入pcd文件保存路径 (直接按回车保存在原目录): 
set /p include_intensity=是否包含强度信息? (y/n, 默认y): 

if "%include_intensity%"=="n" (set intensity_param=--no-intensity) else (set intensity_param=)

if "%pcd_file%"=="" (
    .\bin_to_pcd_converter.exe "%bin_file%" %intensity_param%
) else (
    .\bin_to_pcd_converter.exe "%bin_file%" -o "%pcd_file%" %intensity_param%
)

echo 转换完成!
pause
goto menu

batch_folder:
echo. 
echo 转换整个文件夹中的bin文件
set /p bin_folder=请输入包含bin文件的文件夹路径: 
set /p pcd_folder=请输入pcd文件保存文件夹路径 (直接按回车保存在原目录): 
set /p include_intensity=是否包含强度信息? (y/n, 默认y): 

if "%include_intensity%"=="n" (set intensity_param=--no-intensity) else (set intensity_param=)

if "%pcd_folder%"=="" (
    .\bin_to_pcd_converter.exe "%bin_folder%" %intensity_param%
) else (
    .\bin_to_pcd_converter.exe "%bin_folder%" -o "%pcd_folder%" %intensity_param%
)

echo 批量转换完成!
pause
goto menu

exit:
echo 感谢使用KITTI bin到PCD转换器
exit
'''
    
    # 保存批处理文件
    batch_file = os.path.join(exe_dir, 'run_converter.bat')
    with open(batch_file, 'w', encoding='utf-8') as f:
        f.write(batch_content)
    
    print(f"创建了批处理文件: {batch_file}，双击运行可以打开图形界面进行操作")


def create_readme():
    """创建说明文档"""
    readme_content = '''# KITTI bin文件到PCD文件转换器

## 功能介绍
这个工具可以将KITTI数据集格式的bin点云文件转换为PCD格式文件，支持:
- 转换单个bin文件
- 批量转换文件夹中的所有bin文件
- 自定义保存路径
- 可选是否包含点云强度信息

## 使用方法

### 方法一：使用批处理文件（推荐）
1. 双击运行 `run_converter.bat`
2. 根据菜单提示选择操作：
   - 输入1: 转换单个bin文件
   - 输入2: 转换整个文件夹中的bin文件
   - 输入0: 退出程序
3. 按照提示输入相应的文件路径或文件夹路径

### 方法二：使用命令行
直接在命令行中使用可执行文件：

#### 转换单个文件:
```
bin_to_pcd_converter.exe "path/to/input.bin" -o "path/to/output.pcd"
```

#### 批量转换文件夹:
```
bin_to_pcd_converter.exe "path/to/bin/folder" -o "path/to/output/folder"
```

#### 可选参数:
- `--no-intensity`: 不包含强度信息

## 注意事项
1. 程序需要处理的bin文件应该是KITTI格式的点云数据
2. 如果转换大型点云文件，可能需要一定时间，请耐心等待
3. 转换过程中如有问题，请检查输入路径是否正确
'''
    
    # 保存说明文档
    with open('README.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print("创建了说明文档: README.txt")


if __name__ == '__main__':
    print("开始打包KITTI bin到PCD转换器...")
    create_exe()
    create_readme()
    print("\n所有操作完成!")
    print("请在dist目录中找到bin_to_pcd_converter.exe和run_converter.bat文件")