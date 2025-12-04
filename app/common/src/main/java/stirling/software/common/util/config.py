"""
PDF2Word 配置文件

此配置文件用于 Java 集成的 PDF 转 Word 功能。
文件管理、上传限制等由 Java 端的 TempFileManager 处理。

配置说明：
==========

1. 转换器性能设置
   ENABLE_MULTI_PROCESSING: 是否启用多进程加速转换
   CPU_COUNT: 使用的CPU核心数（建议 2-4 核）

2. Word 文档优化设置
   ENABLE_WORD_OPTIMIZATION: 是否启用转换后的 Word 文档优化
   ENABLE_FONT_OPTIMIZATION: 是否启用字体优化
   
3. 默认字体设置
   DEFAULT_CHINESE_FONT: 中文默认字体（仅用于字体名称为空的情况）
   DEFAULT_ENGLISH_FONT: 英文默认字体（仅用于字体名称为空的情况）

注意事项：
=========
- 字体优化非常保守，只处理明显错误（空字体名、PDF嵌入标识）
- 字体大小、样式（加粗、斜体）等完全不处理，保留原 PDF 样式
- 所有文件和路径管理由 Java 端处理，Python 脚本只负责转换逻辑
"""

# ==================== 转换器性能设置 ====================

# 是否启用多进程转换
# 注意：由于 pdf2docx 与新版 PyMuPDF 存在兼容性问题，暂时禁用多进程
# 错误：AttributeError: 'Rect' object has no attribute 'get_area'
# 临时解决方案：使用单进程模式（False）
ENABLE_MULTI_PROCESSING = False

# 使用的CPU核心数
# - None: 自动检测
# - 数字: 指定核心数（建议 2-4）
# - 单进程模式下此参数无效
CPU_COUNT = 1


# ==================== Word 文档优化设置 ====================

# 是否启用Word文档后处理优化
# 优化内容包括：字体修复、表格格式、段落格式、图片居中等
ENABLE_WORD_OPTIMIZATION = True

# 是否启用字体优化
# True: 修复空字体名和PDF嵌入标识
# False: 跳过字体优化，只做表格和图片优化
ENABLE_FONT_OPTIMIZATION = True


# ==================== 默认字体设置 ====================

# 默认中文字体（仅用于字体名称为空的情况）
DEFAULT_CHINESE_FONT = '宋体'
# 可选：'宋体', '黑体', '微软雅黑', '楷体', '仿宋'

# 默认英文字体（仅用于字体名称为空的情况）
DEFAULT_ENGLISH_FONT = 'Arial'
# 可选：'Arial', 'Times New Roman', 'Calibri'


# ==================== 注意事项 ====================
# 字体优化策略（保守处理）：
# - 字体名称为空 → 使用默认字体
# - 字体名称包含"+"前缀（PDF嵌入标识，如 "ABCDEF+SimSun"） → 清理为 "SimSun" 或映射为 "宋体"
# - 其他所有情况（包括字体大小、样式） → 完全不处理，保留原样
#
# 这样可以确保：
# 1. 修复明显的转换错误
# 2. 最大程度保留原 PDF 的样式和排版
# 3. 不会因为过度优化而破坏文档格式
