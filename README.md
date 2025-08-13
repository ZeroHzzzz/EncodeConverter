# EncodeConverter

一个强大而优雅的文件编码转换工具，支持批量将文件从各种编码格式（如 GBK、Big5、Shift_JIS 等）转换为 UTF-8。提供直观的图形界面和高效的命令行两种使用方式。

## ✨ 特性

| 特性              | 描述                               |
| ----------------- | ---------------------------------- |
| 🎯 **双模式支持** | GUI 图形界面 + 命令行批处理        |
| 🧠 **智能检测**   | 自动识别文件编码，支持置信度调节   |
| 🛡️ **安全可靠**   | 二进制文件检测、备份保护           |
| 📊 **实时反馈**   | 进度条显示、详细日志记录           |
| ⚙️ **高度可配置** | 文件类型过滤、编码选择、批处理选项 |
| 📦 **开箱即用**   | 单文件可执行程序，无需安装 Python  |

## 🚀 快速开始

### 方式一：使用打包好的可执行文件（推荐）

1. 下载 `EncodeConverter.exe`
2. 双击运行启动图形界面，或在命令行中使用

```bash
# 图形界面模式
EncodeConverter.exe

# 命令行模式
EncodeConverter.exe "C:\your\directory" -e .txt .py -b

# 查看帮助
EncodeConverter.exe --help
```

### 方式二：从源码运行

```bash
# 安装依赖
pip install -r requirements.txt

# 图形界面模式
python convert.py

# 命令行模式
python convert.py "C:\your\directory" -e .txt .py -b
```

## 🖥️ 图形界面功能

![GUI Screenshot](screenshot.png)

-   **📂 目录选择**：点击浏览按钮选择处理目录
-   **📄 文件过滤**：指定文件扩展名（如：`.txt .py .csv`）
-   **🎯 编码设置**：选择目标编码（UTF-8、GBK、Big5 等）
-   **🎚️ 置信度调节**：设置编码检测的可信度阈值
-   **📊 进度监控**：实时显示处理进度和文件状态
-   **📋 详细日志**：查看完整的处理过程和结果

## ⌨️ 命令行参数

| 参数                 | 描述              | 示例               |
| -------------------- | ----------------- | ------------------ |
| `directory`          | 要处理的目录路径  | `"C:\Documents"`   |
| `-e, --extensions`   | 文件扩展名过滤    | `-e .txt .py .csv` |
| `-c, --confidence`   | 置信度阈值(0-1.0) | `-c 0.8`           |
| `-b, --backup`       | 创建备份文件      | `-b`               |
| `-sb, --skip-binary` | 跳过二进制文件    | `-sb`              |
| `--gui`              | 启动图形界面      | `--gui`            |

### 使用示例

```bash
# 转换指定目录下的所有文件
EncodeConverter.exe "C:\Documents"

# 只处理特定类型文件并创建备份
EncodeConverter.exe "C:\Project" -e .txt .py .md -b

# 高置信度转换，跳过二进制文件
EncodeConverter.exe "C:\Data" -c 0.9 -sb

# 启动图形界面
EncodeConverter.exe --gui
```

## 🔧 工作原理

1. **📝 文件扫描**：递归遍历指定目录，按扩展名过滤文件
2. **🔍 编码检测**：使用 `chardet` 库智能识别文件编码
3. **✅ 置信度验证**：根据设定阈值判断检测结果可靠性
4. **🛡️ 安全检查**：识别并跳过二进制文件（可选）
5. **💾 备份保护**：转换前创建 `.bak` 备份文件（可选）
6. **🔄 编码转换**：将文件内容转换为目标编码格式
7. **📊 进度反馈**：实时显示处理状态和结果统计

## 📦 自行打包

如果需要重新打包可执行文件：

```bash
# 安装打包工具
pip install pyinstaller

# 打包为单文件可执行程序
pyinstaller --onefile --windowed --name="EncodeConverter" --clean convert.py
```

生成的可执行文件位于 `dist/EncodeConverter.exe`

## ⚠️ 注意事项

-   💡 建议在处理重要文件时启用备份选项
-   🔍 二进制文件检测可能不是 100%准确，请谨慎使用
-   📊 处理大量文件时推荐使用 GUI 模式以便监控进度
-   🛡️ 程序会自动跳过无法可靠检测编码的文件

---

💡 **提示**：首次使用建议先在测试目录上尝试，确认效果后再处理重要文件。
