import sys
import os
import argparse
import traceback
from pdf2docx import Converter
import config
from word_optimizer import WordOptimizer

def convert_pdf_to_word(pdf_path, word_path):
    """
    将PDF转换为Word文档
    """
    try:
        if not os.path.exists(pdf_path):
            print(f"Error: Input file not found: {pdf_path}", file=sys.stderr)
            return False

        # 确保输出目录存在
        output_dir = os.path.dirname(word_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

        print(f"Starting conversion: {pdf_path} -> {word_path}")
        
        # 使用 pdf2docx 进行转换
        cv = Converter(pdf_path)
        
        # 转换，使用配置的优化参数
        cv.convert(
            word_path, 
            start=0, 
            end=None,
            multi_processing=config.ENABLE_MULTI_PROCESSING,
            cpu_count=config.CPU_COUNT
        )
        
        cv.close()
        print("Conversion finished.")
        
        # 后处理优化Word文档（如果启用）
        if getattr(config, 'ENABLE_WORD_OPTIMIZATION', True):
            print("Starting optimization...")
            optimization_report = WordOptimizer.optimize_document(word_path)
            
            if optimization_report['success']:
                print("Optimization successful.")
                if 'optimizations' in optimization_report:
                    for opt in optimization_report['optimizations']:
                        print(f"  - {opt}")
            else:
                print("Optimization failed (non-fatal).")
                if 'errors' in optimization_report:
                    for err in optimization_report['errors']:
                        print(f"  - {err}")
        
        return True

    except Exception as e:
        print(f"Error during conversion: {str(e)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(description='Convert PDF to Word (CLI for Java integration)')
    parser.add_argument('input_pdf', help='Path to input PDF file')
    parser.add_argument('output_docx', help='Path to output DOCX file')
    
    args = parser.parse_args()
    
    success = convert_pdf_to_word(args.input_pdf, args.output_docx)
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == '__main__':
    main()

