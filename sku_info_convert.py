import pandas as pd
import json
import os
import sys

def convert_excel_to_mapping(input_file, output_file="sku_mapping.json"):
    print(f"\033[1;36m[TASK] Starting conversion: {input_file} -> {output_file}\033[0m")
    
    # 1. 检测文件是否存在
    if not os.path.exists(input_file):
        print(f"\033[1;91m[ERROR] Input file '{input_file}' not found.\033[0m")
        return

    try:
        # 2. 读取表格 (识别 Excel 或 CSV)
        if input_file.endswith('.csv'):
            df = pd.read_csv(input_file)
        else:
            df = pd.read_excel(input_file)
            
        print(f"\033[90m[INFO] Loaded {len(df)} rows from table.\033[0m")

        # 3. 检查列名
        required_columns = ['SKU', '名称', '产品类型']
        # 去除可能存在的空格
        df.columns = [c.strip() for c in df.columns]
        
        for col in required_columns:
            if col not in df.columns:
                print(f"\033[1;91m[FAIL] Missing required column: {col}\033[0m")
                print(f"       Available columns: {list(df.columns)}")
                return

        # 4. 构建字典结构
        sku_mapping = {}
        
        # 遍历每一行
        for index, row in df.iterrows():
            # 确保 SKU 是字符串格式，并去除首尾空格
            raw_sku = row['SKU']
            if pd.isna(raw_sku):
                continue
            
            sku_key = str(raw_sku).strip()
            
            # 提取名称和类型
            product_name = str(row['名称']).strip()
            product_type = str(row['产品类型']).strip()
            
            # 组装对象
            sku_mapping[sku_key] = {
                "name": product_name,
                "type": product_type
            }

        # 5. 导出 JSON 文件
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(sku_mapping, f, indent=4, ensure_ascii=False)

        print("-" * 50)
        print(f"\033[1;92m[SUCCESS] Mapping file generated: {output_file}\033[0m")
        print(f"          Total entries: {len(sku_mapping)}")
        print("-" * 50)
        
        # 打印前2个示例供检查
        print("\033[93m[Preview] First 2 entries:\033[0m")
        preview_count = 0
        for k, v in sku_mapping.items():
            print(f'"{k}": {json.dumps(v, ensure_ascii=False)}')
            preview_count += 1
            if preview_count >= 2: break

    except Exception as e:
        print(f"\033[1;91m[PANIC] Conversion failed: {e}\033[0m")

if __name__ == "__main__":
    # 在这里指定文件名，默认为 sku_info.xlsx
    # 如果是 csv 文件，请修改为 'sku_info.csv'
    input_filename = "sku_info.xlsx" 
    
    convert_excel_to_mapping(input_filename)
