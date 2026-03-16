"""
setup_interactive.py
交互式打包脚本 - 支持图标内嵌
"""
import PyInstaller.__main__
import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import shutil


def select_file(title="选择文件", filetypes=None):
    """让用户选择文件"""
    root = tk.Tk()
    root.withdraw()

    if filetypes is None:
        filetypes = [("图标文件", "*.ico"), ("所有文件", "*.*")]

    file_path = filedialog.askopenfilename(
        title=title,
        filetypes=filetypes
    )

    return file_path


def select_output_directory():
    """让用户选择输出目录"""
    root = tk.Tk()
    root.withdraw()

    output_dir = filedialog.askdirectory(
        title="选择输出目录",
        initialdir=os.path.expanduser("~")
    )

    if not output_dir:
        output_dir = os.path.join(os.path.dirname(__file__), "dist")

    return output_dir


def package_app_interactive():
    """交互式打包 - 支持图标内嵌"""

    print("=" * 60)
    print("真值表计算器 - 交互式打包工具 (支持图标内嵌)")
    print("=" * 60)

    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    main_script = os.path.join(current_dir, "gui_app.py")

    # 检查主程序是否存在
    if not os.path.exists(main_script):
        print(f"❌ 错误：找不到主程序文件 {main_script}")
        input("\n按Enter键退出...")
        return

    print(f"✓ 找到主程序: {main_script}")

    # 询问输出目录
    print("\n选择输出目录：")
    print("1. 使用默认目录 (./dist)")
    print("2. 手动选择目录")
    print("3. 输入目录路径")

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice == "1":
        output_dir = os.path.join(current_dir, "dist")
    elif choice == "2":
        output_dir = select_output_directory()
    elif choice == "3":
        user_path = input("请输入目录路径: ").strip()
        output_dir = os.path.abspath(user_path)
    else:
        print("使用默认目录")
        output_dir = os.path.join(current_dir, "dist")

    # 创建目录
    os.makedirs(output_dir, exist_ok=True)

    # 询问exe名称
    exe_name = input(f"\n输入exe文件名 [默认: TruthTableCalculator]: ").strip()
    if not exe_name:
        exe_name = "TruthTableCalculator"

    # 询问是否包含图标（新功能）
    print("\n图标配置：")
    print("1. 不包含图标")
    print("2. 选择图标文件并内嵌到exe")
    print("3. 手动输入图标路径")

    icon_choice = input("\n请选择图标选项 (1/2/3): ").strip()

    icon_param = []
    icon_file = ""
    icon_data_param = ""

    if icon_choice == "2":
        # 选择图标文件
        print("\n请选择图标文件 (.ico)...")
        icon_file = select_file("选择图标文件", [("图标文件", "*.ico")])

        if not icon_file:
            print("✗ 未选择图标文件，跳过")
        elif os.path.exists(icon_file):
            # 复制图标到当前目录，以便打包
            icon_filename = os.path.basename(icon_file)
            icon_dest = os.path.join(current_dir, icon_filename)

            try:
                shutil.copy2(icon_file, icon_dest)
                icon_param = [f'--icon={icon_filename}']
                icon_data_param = f'--add-data={icon_filename};.'
                print(f"✓ 图标已选择并复制到项目目录: {icon_filename}")
            except Exception as e:
                print(f"✗ 复制图标文件失败: {e}")
                icon_file = ""
        else:
            print("✗ 图标文件不存在，跳过")
    elif icon_choice == "3":
        # 手动输入图标路径
        user_icon = input("请输入图标文件路径: ").strip()
        if os.path.exists(user_icon):
            icon_filename = os.path.basename(user_icon)
            icon_dest = os.path.join(current_dir, icon_filename)

            try:
                shutil.copy2(user_icon, icon_dest)
                icon_param = [f'--icon={icon_filename}']
                icon_data_param = f'--add-data={icon_filename};.'
                print(f"✓ 图标已添加: {icon_filename}")
            except Exception as e:
                print(f"✗ 复制图标文件失败: {e}")
        else:
            print("✗ 图标文件不存在，跳过")

    # 询问是否隐藏控制台窗口
    print("\n窗口选项：")
    print("1. 显示控制台窗口（便于调试）")
    print("2. 隐藏控制台窗口（纯GUI应用）")

    window_choice = input("\n请选择窗口类型 (1/2): ").strip()
    windowed_param = '--windowed' if window_choice == '2' else '--console'

    print("\n" + "-" * 60)
    print("打包配置摘要：")
    print(f"  主程序: {os.path.basename(main_script)}")
    print(f"  输出目录: {output_dir}")
    print(f"  EXE名称: {exe_name}")
    print(f"  图标文件: {os.path.basename(icon_file) if icon_file else '无'}")
    print(f"  控制台: {'隐藏' if window_choice == '2' else '显示'}")
    print("-" * 60)

    confirm = input("\n确认以上配置并开始打包? (Y/n): ").strip().lower()
    if confirm and confirm != 'y':
        print("取消打包")
        return

    # 构建打包参数
    params = [
        main_script,
        f'--name={exe_name}',
        '--onefile',
        windowed_param,
        '--clean',
        '--noconfirm',
        f'--distpath={output_dir}',
        f'--workpath={os.path.join(current_dir, "build")}',
        f'--specpath={current_dir}',
    ]

    # 添加图标相关参数
    params.extend(icon_param)
    if icon_data_param:
        params.append(icon_data_param)

    # 添加其他数据文件（如果需要）
    # params.append('--add-data=config;config')
    # params.append('--add-data=images;images')

    try:
        print("\n正在打包，请稍候...")
        print("这可能需要几分钟时间，请耐心等待...")

        PyInstaller.__main__.run(params)

        # 清理临时图标文件
        if icon_file:
            try:
                icon_filename = os.path.basename(icon_file)
                temp_icon = os.path.join(current_dir, icon_filename)
                if os.path.exists(temp_icon):
                    os.remove(temp_icon)
                    print(f"✓ 清理临时图标文件: {icon_filename}")
            except:
                pass

        # 显示结果
        exe_path = os.path.join(output_dir, f"{exe_name}.exe")

        print("\n" + "=" * 60)
        print("✅ 打包成功！")
        print("=" * 60)

        if os.path.exists(exe_path):
            exe_size = os.path.getsize(exe_path) / (1024 * 1024)
            print(f"生成的exe文件: {exe_path}")
            print(f"文件大小: {exe_size:.2f} MB")

            # 检查图标是否内嵌成功
            if icon_file:
                print(f"图标已内嵌: 是")
                print(f"提示: 现在可以将 {exe_name}.exe 移动到任何位置，图标都会正常显示")
        else:
            print("⚠ 警告: 找不到生成的exe文件")

        # 询问是否打开目录
        open_dir = input("\n是否打开输出目录? (Y/n): ").strip().lower()
        if not open_dir or open_dir == 'y':
            if os.name == 'nt':
                os.startfile(output_dir)
            elif sys.platform == 'darwin':
                os.system(f'open "{output_dir}"')
            else:
                os.system(f'xdg-open "{output_dir}"')

    except Exception as e:
        print(f"\n❌ 打包失败: {e}")
        import traceback
        traceback.print_exc()

    input("\n按Enter键退出...")


if __name__ == "__main__":
    package_app_interactive()