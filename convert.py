import os
import argparse
import sys
from chardet import detect
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
from pathlib import Path

def is_binary_content(content):
    """判断文件是否为二进制文件"""
    # 检查是否包含空字节
    if b'\x00' in content:
        return True
    
    # 检查非文本字符的比例
    text_chars = bytearray({7, 8, 9, 10, 12, 13, 27} | set(range(0x20, 0x100)) - {0x7f})
    non_text = content.translate(None, text_chars)
    
    # 如果非文本字符超过30%，认为是二进制文件
    if len(content) > 0 and len(non_text) / len(content) > 0.30:
        return True
        
    return False

def backup_file(file_path):
    """备份文件"""
    backup_path = file_path + '.bak'
    os.rename(file_path, backup_path)
    print(f"已创建备份: {backup_path}")

def convert_encoding(file_path, target_encoding='utf-8', confidence_threshold=0.5, skip_binary=False, backup=False):
    """转换文件编码"""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()

        if skip_binary and is_binary_content(content):
            print(f"跳过二进制文件: {file_path}")
            return

        result = detect(content)
        encoding = result['encoding']
        confidence = result['confidence']

        if confidence < confidence_threshold:
            print(f"跳过 {file_path}: 编码检测置信度过低 ({confidence:.2f} < {confidence_threshold})")
            return

        if backup:
            backup_file(file_path)

        if encoding != target_encoding:
            new_content = content.decode(encoding, errors='ignore').encode(target_encoding, errors='ignore')
            with open(file_path, 'wb') as f:
                f.write(new_content)
            print(f"成功转换文件编码: {file_path} -> {target_encoding.upper()}")
        else:
            print(f"文件已经是目标编码: {file_path}")

    except Exception as e:
        print(f"处理 {file_path} 时出错: {type(e).__name__} - {e}")

def process_directory(directory, extensions=None, confidence_threshold=0.5, backup=False, skip_binary=False):
    """遍历目录并处理文件"""
    if extensions:
        extensions = set(extensions)
    for root, _, files in os.walk(directory):
        for file in files:
            if extensions and not any(file.endswith(ext) for ext in extensions):
                continue
            file_path = os.path.join(root, file)
            convert_encoding(file_path, confidence_threshold=confidence_threshold, skip_binary=skip_binary, backup=backup)

class EncodingConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("文件编码转换工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 变量初始化
        self.selected_directory = tk.StringVar()
        self.confidence_threshold = tk.DoubleVar(value=0.5)
        self.create_backup = tk.BooleanVar(value=False)
        self.skip_binary = tk.BooleanVar(value=True)
        self.target_encoding = tk.StringVar(value="utf-8")
        self.file_extensions = tk.StringVar(value="")
        
        # 进度相关
        self.total_files = 0
        self.processed_files = 0
        self.is_processing = False
        
        # 创建主框架
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 主容器
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # 目录选择
        ttk.Label(main_frame, text="选择目录:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        dir_frame = ttk.Frame(main_frame)
        dir_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        dir_frame.columnconfigure(0, weight=1)
        
        self.dir_entry = ttk.Entry(dir_frame, textvariable=self.selected_directory, state="readonly")
        self.dir_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(dir_frame, text="浏览", command=self.browse_directory).grid(row=0, column=1)
        
        # 文件扩展名
        ttk.Label(main_frame, text="文件扩展名:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.file_extensions, width=30).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        ttk.Label(main_frame, text="(例如: .txt .py .csv，留空处理所有文件)", font=("TkDefaultFont", 8)).grid(row=1, column=2, sticky=tk.W, padx=(5, 0))
        
        # 目标编码
        ttk.Label(main_frame, text="目标编码:").grid(row=2, column=0, sticky=tk.W, pady=5)
        encoding_combo = ttk.Combobox(main_frame, textvariable=self.target_encoding, values=["utf-8", "gbk", "big5", "shift_jis"], state="readonly")
        encoding_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # 置信度阈值
        ttk.Label(main_frame, text="置信度阈值:").grid(row=3, column=0, sticky=tk.W, pady=5)
        confidence_frame = ttk.Frame(main_frame)
        confidence_frame.grid(row=3, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        self.confidence_scale = ttk.Scale(confidence_frame, from_=0.0, to=1.0, variable=self.confidence_threshold, orient=tk.HORIZONTAL)
        self.confidence_scale.grid(row=0, column=0, sticky=(tk.W, tk.E))
        confidence_frame.columnconfigure(0, weight=1)
        
        self.confidence_label = ttk.Label(confidence_frame, text="0.5")
        self.confidence_label.grid(row=0, column=1, padx=(5, 0))
        
        self.confidence_scale.configure(command=self.update_confidence_label)
        
        # 选项
        options_frame = ttk.LabelFrame(main_frame, text="选项", padding="5")
        options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Checkbutton(options_frame, text="创建备份文件 (.bak)", variable=self.create_backup).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="跳过二进制文件", variable=self.skip_binary).grid(row=0, column=1, sticky=tk.W, padx=(20, 0))
        
        # 进度条
        progress_frame = ttk.LabelFrame(main_frame, text="进度", padding="5")
        progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        progress_frame.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="准备就绪")
        self.progress_label.grid(row=1, column=0, sticky=tk.W)
        
        # 控制按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="开始转换", command=self.start_conversion)
        self.start_button.grid(row=0, column=0, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="停止", command=self.stop_conversion, state="disabled")
        self.stop_button.grid(row=0, column=1, padx=5)
        
        ttk.Button(button_frame, text="清空日志", command=self.clear_log).grid(row=0, column=2, padx=5)
        
        # 日志输出
        log_frame = ttk.LabelFrame(main_frame, text="处理日志", padding="5")
        log_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, state="disabled")
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def browse_directory(self):
        """浏览并选择目录"""
        directory = filedialog.askdirectory(title="选择要处理的目录")
        if directory:
            self.selected_directory.set(directory)
            
    def update_confidence_label(self, value):
        """更新置信度标签"""
        self.confidence_label.config(text=f"{float(value):.2f}")
        
    def log_message(self, message):
        """添加日志消息"""
        self.log_text.config(state="normal")
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state="disabled")
        self.root.update_idletasks()
        
    def clear_log(self):
        """清空日志"""
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")
        
    def count_files(self, directory, extensions):
        """计算需要处理的文件数量"""
        count = 0
        for root, _, files in os.walk(directory):
            for file in files:
                if not extensions or any(file.lower().endswith(ext.lower()) for ext in extensions):
                    count += 1
        return count

    def convert_encoding_gui(self, file_path, target_encoding, confidence_threshold, skip_binary, backup):
        """GUI版本的转换文件编码函数"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()

            if skip_binary and is_binary_content(content):
                self.log_message(f"跳过二进制文件: {file_path}")
                return True

            result = detect(content)
            encoding = result['encoding']
            confidence = result['confidence']

            if confidence < confidence_threshold:
                self.log_message(f"跳过 {file_path}: 编码检测置信度过低 ({confidence:.2f} < {confidence_threshold})")
                return True

            if backup:
                backup_file(file_path)
                self.log_message(f"已创建备份: {file_path}.bak")

            if encoding != target_encoding:
                new_content = content.decode(encoding, errors='ignore').encode(target_encoding, errors='ignore')
                with open(file_path, 'wb') as f:
                    f.write(new_content)
                self.log_message(f"成功转换: {file_path} [{encoding}] → [{target_encoding.upper()}]")
            else:
                self.log_message(f"文件已经是目标编码: {file_path}")
            
            return True

        except Exception as e:
            self.log_message(f"处理 {file_path} 时出错: {type(e).__name__} - {e}")
            return False
            
    def process_files(self):
        """处理文件的主函数"""
        directory = self.selected_directory.get()
        if not directory:
            messagebox.showerror("错误", "请先选择一个目录")
            return
            
        if not os.path.exists(directory):
            messagebox.showerror("错误", f"目录不存在: {directory}")
            return
            
        # 获取参数
        extensions_str = self.file_extensions.get().strip()
        extensions = [ext.strip() for ext in extensions_str.split()] if extensions_str else None
        confidence_threshold = self.confidence_threshold.get()
        skip_binary = self.skip_binary.get()
        backup = self.create_backup.get()
        target_encoding = self.target_encoding.get()
        
        # 计算文件总数
        self.log_message("正在扫描文件...")
        self.total_files = self.count_files(directory, extensions)
        
        if self.total_files == 0:
            self.log_message("没有找到匹配的文件")
            self.finish_processing()
            return
            
        self.log_message(f"找到 {self.total_files} 个文件")
        self.log_message("=" * 50)
        
        self.processed_files = 0
        success_count = 0
        
        # 处理文件
        for root, _, files in os.walk(directory):
            if not self.is_processing:
                break
                
            for file in files:
                if not self.is_processing:
                    break
                    
                if extensions and not any(file.lower().endswith(ext.lower()) for ext in extensions):
                    continue
                    
                file_path = os.path.join(root, file)
                
                # 更新进度
                self.processed_files += 1
                progress = (self.processed_files / self.total_files) * 100
                self.progress_var.set(progress)
                self.progress_label.config(text=f"正在处理: {self.processed_files}/{self.total_files} - {os.path.basename(file)}")
                
                # 转换文件
                if self.convert_encoding_gui(file_path, target_encoding, confidence_threshold, skip_binary, backup):
                    success_count += 1
                    
        # 完成处理
        if self.is_processing:
            self.log_message("=" * 50)
            self.log_message(f"处理完成! 成功处理 {success_count}/{self.processed_files} 个文件")
        else:
            self.log_message("处理已停止")
            
        self.finish_processing()
        
    def start_conversion(self):
        """开始转换"""
        if not self.selected_directory.get():
            messagebox.showerror("错误", "请先选择一个目录")
            return
            
        self.is_processing = True
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.progress_var.set(0)
        self.progress_label.config(text="准备开始...")
        
        # 在新线程中运行处理过程
        self.processing_thread = threading.Thread(target=self.process_files)
        self.processing_thread.daemon = True
        self.processing_thread.start()
        
    def stop_conversion(self):
        """停止转换"""
        self.is_processing = False
        self.progress_label.config(text="正在停止...")
        
    def finish_processing(self):
        """完成处理"""
        self.is_processing = False
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.progress_label.config(text="处理完成")

def run_gui():
    """运行GUI界面"""
    root = tk.Tk()
    app = EncodingConverterGUI(root)
    root.mainloop()

def run_cli():
    """运行命令行界面"""
    # 检查是否有命令行参数
    if len(sys.argv) == 1:
        # 没有参数，启动GUI
        run_gui()
        return
    
    # 修复打包后的GUI应用中stdout为None的问题
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')
    
    parser = argparse.ArgumentParser(description="文件编码转换工具（GBK/Big5等 → UTF-8）",
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    
    parser.add_argument("directory", nargs='?', help="需要处理的目录路径（支持相对路径）")
    parser.add_argument("-e", "--extensions", nargs='+', help="指定要处理的文件扩展名（例如 .txt .csv）")
    parser.add_argument("-c", "--confidence", type=float, default=0.5, help="编码检测的最小置信度阈值（0-1.0）")
    parser.add_argument("-b", "--backup", action="store_true", help="转换前创建.bak备份文件")
    parser.add_argument("-sb", "--skip-binary", action="store_true", help="跳过可能的二进制文件")
    parser.add_argument("--gui", action="store_true", help="启动图形界面")

    try:
        args = parser.parse_args()
    except SystemExit as e:
        # 在打包环境中，如果是--help等命令，尝试创建一个简单的消息框显示帮助
        if len(sys.argv) > 1 and ('--help' in sys.argv or '-h' in sys.argv):
            try:
                import tkinter as tk
                from tkinter import messagebox
                root = tk.Tk()
                root.withdraw()  # 隐藏主窗口
                help_text = """文件编码转换工具使用方法:

命令行模式:
EncodeConverter.exe <目录路径> [选项]

选项:
-e, --extensions     指定文件扩展名 (如: .txt .csv)
-c, --confidence     置信度阈值 (0-1.0, 默认0.5)
-b, --backup         创建备份文件
-sb, --skip-binary   跳过二进制文件
--gui               启动图形界面

GUI模式:
直接双击运行或使用 --gui 参数"""
                messagebox.showinfo("使用帮助", help_text)
                root.destroy()
            except:
                pass
        return
    
    # 如果指定了 --gui 参数，启动GUI
    if args.gui:
        run_gui()
        return
    
    # 如果没有提供目录参数，启动GUI
    if not args.directory:
        run_gui()
        return
    
    target_dir = os.path.abspath(args.directory)

    if not os.path.exists(target_dir):
        print(f"错误: 目录不存在 {target_dir}")
        sys.exit(1)

    print("\n[当前配置]")
    print(f"目标目录: {target_dir}")
    print(f"文件类型: {args.extensions or '全部文件'}")
    print(f"置信阈值: {args.confidence:.1f}")
    print(f"备份文件: {'是' if args.backup else '否'}")
    print(f"跳过二进制: {'是' if args.skip_binary else '否'}")
    print("=" * 50 + "\n")

    process_directory(target_dir, args.extensions, args.confidence, args.backup, args.skip_binary)

if __name__ == "__main__":
    run_cli()