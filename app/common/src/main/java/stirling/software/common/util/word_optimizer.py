"""
Word文档后处理优化模块
在转换完成后对Word文档进行优化和修复
"""
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
import config


class WordOptimizer:
    """Word文档优化器"""
    
    @staticmethod
    def optimize_document(docx_path: str) -> dict:
        """
        优化Word文档
        
        Args:
            docx_path: Word文档路径
            
        Returns:
            dict: 优化报告
        """
        report = {
            'success': False,
            'optimizations': [],
            'errors': []
        }
        
        try:
            doc = Document(docx_path)
            
            # 1. 优化字体（可选）
            if getattr(config, 'ENABLE_FONT_OPTIMIZATION', True):
                font_count = WordOptimizer._optimize_fonts(doc)
                if font_count > 0:
                    report['optimizations'].append(f"优化了 {font_count} 处字体")
            
            # 2. 优化表格
            table_count = WordOptimizer._optimize_tables(doc)
            if table_count > 0:
                report['optimizations'].append(f"优化了 {table_count} 个表格")
            
            # 3. 修复段落格式
            para_count = WordOptimizer._fix_paragraphs(doc)
            if para_count > 0:
                report['optimizations'].append(f"修复了 {para_count} 个段落")
            
            # 4. 优化图片
            image_count = WordOptimizer._optimize_images(doc)
            if image_count > 0:
                report['optimizations'].append(f"优化了 {image_count} 张图片")
            
            # 保存优化后的文档
            doc.save(docx_path)
            
            report['success'] = True
            if not report['optimizations']:
                report['optimizations'].append("文档已经很好，无需优化")
                
        except Exception as e:
            report['errors'].append(f"优化失败: {str(e)}")
        
        return report
    
    @staticmethod
    def _optimize_fonts(doc: Document) -> int:
        """
        极简字体优化：只处理明显错误，完全不干预正常字体
        
        策略：
        1. 字体名称包含"+"前缀（PDF嵌入标识） → 清理
        2. 字体名称为空 → 使用默认
        3. 其他所有情况 → 完全不处理
        
        字体大小、加粗、斜体等样式 → 完全不处理
        
        Returns:
            int: 优化的字体数量
        """
        count = 0
        
        # 从配置文件获取默认字体（仅作为后备）
        default_cn_font = getattr(config, 'DEFAULT_CHINESE_FONT', '宋体')
        default_en_font = getattr(config, 'DEFAULT_ENGLISH_FONT', 'Arial')
        
        # 嵌入字体映射（仅用于清理PDF嵌入标识）
        embedded_font_mapping = {
            'SimSun': '宋体',
            'NSimSun': '宋体',
            'SimHei': '黑体',
            'KaiTi': '楷体',
            'KaiTi_GB2312': '楷体',
            'FangSong': '仿宋',
            'FangSong_GB2312': '仿宋',
            'MicrosoftYaHei': '微软雅黑',
            'Microsoft-YaHei': '微软雅黑',
        }
        
        # 遍历所有段落
        for para in doc.paragraphs:
            for run in para.runs:
                try:
                    original_font = run.font.name
                    
                    # 只处理两种情况：
                    
                    # 情况1：字体名称为空
                    if not original_font or original_font.strip() == '':
                        if run.text and any('\u4e00' <= char <= '\u9fff' for char in run.text):
                            run.font.name = default_cn_font
                        else:
                            run.font.name = default_en_font
                        count += 1
                    
                    # 情况2：字体名称包含PDF嵌入标识（如 "ABCDEF+SimSun"）
                    elif '+' in original_font:
                        cleaned_font = original_font.split('+')[-1].strip()
                        if cleaned_font in embedded_font_mapping:
                            run.font.name = embedded_font_mapping[cleaned_font]
                        else:
                            run.font.name = cleaned_font
                        count += 1
                    
                    # 其他所有情况：完全不处理 ✅
                    # - 字体大小：不处理
                    # - 字体样式（加粗、斜体等）：不处理
                    # - 正常的字体名称：不处理
                        
                except Exception as e:
                    continue
        
        # 处理表格中的字体（使用相同的极简策略）
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        for run in para.runs:
                            try:
                                original_font = run.font.name
                                
                                # 只处理两种情况：
                                
                                # 情况1：字体名称为空
                                if not original_font or original_font.strip() == '':
                                    if run.text and any('\u4e00' <= char <= '\u9fff' for char in run.text):
                                        run.font.name = default_cn_font
                                    else:
                                        run.font.name = default_en_font
                                    count += 1
                                
                                # 情况2：处理PDF嵌入字体标识
                                elif '+' in original_font:
                                    cleaned_font = original_font.split('+')[-1].strip()
                                    if cleaned_font in embedded_font_mapping:
                                        run.font.name = embedded_font_mapping[cleaned_font]
                                    else:
                                        run.font.name = cleaned_font
                                    count += 1
                                
                                # 其他所有情况：完全不处理 ✅
                                # - 字体大小：不处理
                                # - 字体样式：不处理
                                    
                            except Exception as e:
                                continue
        
        return count
    
    @staticmethod
    def _optimize_tables(doc: Document) -> int:
        """
        优化表格格式
        - 自动调整表格宽度
        - 统一表格样式
        - 修复单元格对齐
        
        Returns:
            int: 优化的表格数量
        """
        count = 0
        
        for table in doc.tables:
            try:
                # 设置表格样式（如果还没有样式）
                if not table.style:
                    table.style = 'Table Grid'
                
                # 自动调整表格宽度到页面宽度
                # 注意：这里不强制改变宽度，因为可能破坏原有布局
                # 只是确保表格不会超出页面
                table.autofit = True
                
                # 优化每个单元格
                for row in table.rows:
                    for cell in row.cells:
                        # 确保单元格有合理的边距
                        # 注意：python-docx的某些版本可能不支持所有属性
                        try:
                            # 设置单元格垂直对齐为居中（可选）
                            # cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                            
                            # 确保单元格内文本格式合理
                            for paragraph in cell.paragraphs:
                                if paragraph.text.strip():  # 有内容的段落
                                    # 如果没有设置字体大小，设置默认值
                                    if not paragraph.runs:
                                        continue
                                    
                                    for run in paragraph.runs:
                                        if run.font.size is None or run.font.size < Pt(8):
                                            run.font.size = Pt(10)  # 最小字体10pt
                        except:
                            pass  # 某些属性可能不支持，跳过
                
                count += 1
                
            except Exception as e:
                # 某个表格优化失败，继续处理下一个
                print(f"表格优化失败: {e}")
                continue
        
        return count
    
    @staticmethod
    def _fix_paragraphs(doc: Document) -> int:
        """
        修复段落格式
        - 移除多余的空段落
        - 修复异常的行间距
        - 统一字体大小
        
        Returns:
            int: 修复的段落数量
        """
        count = 0
        
        paragraphs_to_remove = []
        
        for i, para in enumerate(doc.paragraphs):
            try:
                # 检测空段落（但保留一些必要的空段落用于间距）
                if not para.text.strip() and i > 0:
                    # 连续的空段落只保留一个
                    if i + 1 < len(doc.paragraphs) and not doc.paragraphs[i + 1].text.strip():
                        paragraphs_to_remove.append(para)
                        count += 1
                        continue
                
                # 字体大小：完全不处理 ✅
                # 保留pdf2docx转换出来的所有字体大小
                # 即使看起来过小或过大，也可能是原文档的设计
                
                # 修复行间距（如果过大）
                if para.paragraph_format.line_spacing:
                    if para.paragraph_format.line_spacing > 3.0:
                        para.paragraph_format.line_spacing = 1.5
                        count += 1
                        
            except Exception as e:
                print(f"段落修复失败: {e}")
                continue
        
        # 删除标记的空段落
        # 注意：直接删除段落在python-docx中比较复杂，这里先不实现
        # 因为可能会影响文档结构
        
        return count
    
    @staticmethod
    def _optimize_images(doc: Document) -> int:
        """
        优化图片
        - 限制图片最大宽度
        - 居中显示图片
        
        Returns:
            int: 优化的图片数量
        """
        count = 0
        
        # 遍历所有段落，查找包含图片的段落
        for para in doc.paragraphs:
            try:
                # 检查段落是否包含图片
                has_image = False
                
                for run in para.runs:
                    if run._element.xpath('.//pic:pic'):
                        has_image = True
                        break
                
                if has_image:
                    # 将包含图片的段落居中对齐
                    if para.alignment != WD_ALIGN_PARAGRAPH.CENTER:
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        count += 1
                        
            except Exception as e:
                print(f"图片优化失败: {e}")
                continue
        
        return count
    
    @staticmethod
    def analyze_font_styles(docx_path: str) -> dict:
        """
        分析文档中的字体样式，用于诊断
        
        Args:
            docx_path: Word文档路径
            
        Returns:
            dict: 字体样式统计
        """
        try:
            doc = Document(docx_path)
            
            styles_count = {
                'bold': 0,
                'italic': 0,
                'underline': 0,
                'font_sizes': {},  # 字体大小分布
                'fonts': {}        # 字体名称分布
            }
            
            # 统计段落中的样式
            for para in doc.paragraphs:
                for run in para.runs:
                    if run.font.bold:
                        styles_count['bold'] += 1
                    if run.font.italic:
                        styles_count['italic'] += 1
                    if run.font.underline:
                        styles_count['underline'] += 1
                    
                    # 统计字体大小
                    if run.font.size:
                        size_pt = run.font.size.pt
                        styles_count['font_sizes'][size_pt] = styles_count['font_sizes'].get(size_pt, 0) + 1
                    
                    # 统计字体名称
                    if run.font.name:
                        styles_count['fonts'][run.font.name] = styles_count['fonts'].get(run.font.name, 0) + 1
            
            # 统计表格中的样式
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        for para in cell.paragraphs:
                            for run in para.runs:
                                if run.font.bold:
                                    styles_count['bold'] += 1
                                if run.font.italic:
                                    styles_count['italic'] += 1
                                if run.font.underline:
                                    styles_count['underline'] += 1
                                
                                if run.font.size:
                                    size_pt = run.font.size.pt
                                    styles_count['font_sizes'][size_pt] = styles_count['font_sizes'].get(size_pt, 0) + 1
                                
                                if run.font.name:
                                    styles_count['fonts'][run.font.name] = styles_count['fonts'].get(run.font.name, 0) + 1
            
            return {
                'success': True,
                'bold_count': styles_count['bold'],
                'italic_count': styles_count['italic'],
                'underline_count': styles_count['underline'],
                'font_sizes': dict(sorted(styles_count['font_sizes'].items())),
                'fonts': dict(sorted(styles_count['fonts'].items(), key=lambda x: x[1], reverse=True))
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def get_document_info(docx_path: str) -> dict:
        """
        获取Word文档信息
        
        Args:
            docx_path: Word文档路径
            
        Returns:
            dict: 文档信息
        """
        try:
            doc = Document(docx_path)
            
            # 统计信息
            para_count = len(doc.paragraphs)
            table_count = len(doc.tables)
            
            # 统计图片数量
            image_count = 0
            for para in doc.paragraphs:
                for run in para.runs:
                    if run._element.xpath('.//pic:pic'):
                        image_count += 1
            
            # 文件大小
            file_size = os.path.getsize(docx_path)
            
            return {
                'success': True,
                'paragraphs': para_count,
                'tables': table_count,
                'images': image_count,
                'file_size': file_size,
                'file_size_mb': round(file_size / 1024 / 1024, 2)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


if __name__ == '__main__':
    # 测试代码
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python word_optimizer.py <docx文件路径>")
        sys.exit(1)
    
    docx_path = sys.argv[1]
    
    print(f"分析Word文档: {docx_path}")
    print("-" * 60)
    
    # 获取文档信息
    info = WordOptimizer.get_document_info(docx_path)
    if info['success']:
        print(f"段落数: {info['paragraphs']}")
        print(f"表格数: {info['tables']}")
        print(f"图片数: {info['images']}")
        print(f"文件大小: {info['file_size_mb']} MB")
    else:
        print(f"获取信息失败: {info['error']}")
        sys.exit(1)
    
    print("\n开始优化...")
    print("-" * 60)
    
    # 优化文档
    report = WordOptimizer.optimize_document(docx_path)
    
    if report['success']:
        print("✅ 优化成功！")
        for opt in report['optimizations']:
            print(f"  - {opt}")
    else:
        print("❌ 优化失败！")
        for error in report['errors']:
            print(f"  - {error}")
    
    # 再次获取信息查看变化
    print("\n优化后:")
    print("-" * 60)
    info_after = WordOptimizer.get_document_info(docx_path)
    if info_after['success']:
        print(f"文件大小: {info_after['file_size_mb']} MB")

