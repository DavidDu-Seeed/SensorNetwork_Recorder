import json
import datetime
import os
import re
import uuid
import time
import sys

def get_valid_filename(s):

    # 清洗文件名，去除特殊字符。
    s = str(s).strip().replace(' ', '_')
    return re.sub(r'(?u)[^-\w.]', '', s)

def load_sku_mapping(file_path="sku_mapping.json"):

    # 加载SKU-产品名称映射文件
    mapping = {}

    base_dir = os.path.dirname(os.path.abspath(__file__))
    full_path = os.path.join(base_dir, file_path)

    if os.path.exists(full_path):
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                mapping = json.load(f)
            # 加载成功提示
            print(f"\033[32m[SUCCESS] External SKU mapping loaded: {len(mapping)} entries found.\033[0m \n")
        except Exception as e:
            # 加载失败
            print(f"\033[91m[ERROR] Error loading mapping file: {e}\033[0m \n")
    else:
        # 文件不存在
        print(f"\033[91m[ATTENTION] No mapping file ({file_path}) found. Using SKU as name.\033[0m \n")
    return mapping

def print_startup_logo():

    #ANSI 绿色 (Cyan) \033[32m
    logo = r"""
    \033[32m
       _____                                  _   __     __                      __  
      / ___/___  ____  _________  _________  / | / /__  / /__      ______  _____/ /__
      \__ \/ _ \/ __ \/ ___/ __ \/ ___/ __ \/  |/ / _ \/ __/ | /| / / __ \/ ___/ //_/
     ___/ /  __/ / / (__  ) /_/ / /  / / / / /|  /  __/ /_ | |/ |/ / /_/ / /  / ,<   
    /____/\___/_/ /_/____/\____/_/  /_/ /_/_/ |_/\___/\__/ |__/|__/\____/_/  /_/|_|  
        ____                           __                                            
       / __ \___  _________  _________/ /__  _____                                   
      / /_/ / _ \/ ___/ __ \/ ___/ __  / _ \/ ___/                                   
     / _, _/  __/ /__/ /_/ / /  / /_/ /  __/ /                                       
    /_/ |_|\___/\___/\____/_/   \__,_/\___/_/                                        
    \033[0m
    """

    print(logo.replace('\\033', '\033'))
    # time.sleep(0.5) 

    header_info = f"""

\033[90m/*
 * SensorNetwork Recorder: FAQ Acquisition & Product Knowledge Base Entry
 *
 * Copyright (C) {datetime.datetime.now().year} Seeed Studio Corp.
 *
 * This program is intended for LLM Fine-tuning data ingestion.
 *
 * Version: v1.0
 * Description: Implements structured JSON serialization for downstream 
 *              vector database injection.
 */\033[0m
"""
    # 打印日志
    for line in header_info.strip().split('\n'):
        print(line)
        # time.sleep(0.05)
    print("\n")

def get_multiline_input(prompt_text, is_optional=False):

    # 多行输入函数
    # 持续读取输入，直到遇到单独一行的 'END'
    # 自动保留粘贴文本中的换行符和缩进

    print(f"\n{prompt_text}")
    # print("\033[90m提示：\n支持直接粘贴整段文本/代码\n输入结束后，请另起一行输入 'END' 并回车保存\n输入':u'撤销上一行输入\033[0m")
    
    lines = []
    while True:
        try:
            # 读取一行内容
            line = input()

            # 输入 "：u" （undo）撤销上一行输入
            if line.strip() == ':u':
                if len(lines) > 0:
                    removed = lines.pop()
                    # 截取一部分显示，防止刷屏
                    preview = removed[:40] + "..." if len(removed) > 40 else removed
                    # 使用 ANSI 上移光标+清除行，或者直接打印提示
                    print(f"\033[32m[UNDO] 已撤销上一行: \"{preview}\"\033[0m")
                    # print(f"\033[90m       (当前缓存行数: {len(lines)})\033[0m")

                else:
                    print("\033[91m[ERROR] 无可撤销内容\033[0m")
                continue # 跳过后续处理，进入下一次循环

            # if not line:
            #     break
            
            # 判断结束条件：去除前后空格后是否为 END
            if line.strip().upper() == 'END':
                break
            
            # 将读取到的原始行（保留行首缩进）加入列表
            lines.append(line)

        except EOFError:
            break
            
    # 使用标准换行符 \n 将列表中的所有行进行拼接
    content = '\n'.join(str(x) for x in lines)
    
    if not content and not is_optional:
        print("\033[91m[ERROR] 输入内容不能为空，请重新输入。\033[0m")
        return get_multiline_input(prompt_text, is_optional)

    return content

def merge_database(uuid):

    # 遍历 data 文件夹，合并所有 json 文件，导出到 output 文件夹
    # print("\n\033[92m[SYSTEM] Starting Data Merge Process...\033[0m")
    
    current_dir = os.getcwd()
    data_dir = os.path.join(current_dir, "data")
    output_dir = os.path.join(current_dir, "output")
    
    # 检查源文件夹
    if not os.path.exists(data_dir):
        print(f"\033[91m[ERROR] Data directory '{data_dir}' not found.\033[0m")
        return

    # 检查并创建输出文件夹
    if not os.path.exists(output_dir):
        try:
            os.makedirs(output_dir)
            print(f"\033[92m[SYSTEM] Created output directory: {output_dir}\033[0m")
        except Exception as e:
            print(f"\033[91m[ERROR] Failed to create output directory: {e}\033[0m")
            return

    # 收集数据
    merged_list = []
    file_list = [f for f in os.listdir(data_dir) if f.endswith('.json')]
    
    if not file_list:
        print("\033[91m[ERROR] No JSON files found in data directory.\033[0m")
        return

    print(f"\033[92m[SYSTEM] Found {len(file_list)} files. Merging...\033[0m")

    for filename in file_list:
        file_path = os.path.join(data_dir, filename)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data_item = json.load(f)
                merged_list.append(data_item)
        except Exception as e:
            print(f"\033[91m[ERROR] Failed to load {filename}: {e}\033[0m")

    # 写入输出文件 (txt格式，但内容为结构化JSON列表)
    output_filename = f"merged_dataset_{uuid}.txt"
    output_path = os.path.join(output_dir, output_filename)
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            # indent=4 保证逻辑结构清晰可见
            json.dump(merged_list, f, indent=4, ensure_ascii=False)
            
        time.sleep(0.5)

        print(f"\033[92m[SUCCESS] Merged {len(merged_list)} records into:\033[0m")
        print(f"Path: {output_path}")
    except Exception as e:
        print(f"\033[91m[ERROR] Failed to write merged file: {e}\033[0m")

def main():
    print_startup_logo()

    time.sleep(0.5)

    sku_mapping = load_sku_mapping()

    print(">>> 感谢您对 SensorNetwork 产品线的贡献 \n")
    print(">>> 按 Ctrl+C 可随时退出 \n")
    print("\033[93m------ 开始录入元数据 ------\033[0m\n")
    
    try:
        sku = input("\033[1m请输入产品SKU:\033[0m ").strip()

        # 如果映射表中存在该SKU，则使用对应的名称；否则默认使用SKU本身
        # product_name = sku_mapping.get(sku, sku)
        # if product_name != sku:
        #     print(f"\033[1;32m>>> 识别到产品名称: {product_name}\033[0m")

        # 智能解析 SKU 映射信息
        product_name = sku
        product_type = "未分类设备" # Default Category Name
        
        mapping_data = sku_mapping.get(sku)
        
        if mapping_data:
            if isinstance(mapping_data, dict):
                # 结构：{"name": "xxx", "type": "xxx"}
                product_name = mapping_data.get("name", sku)
                product_type = mapping_data.get("type", "未分类设备")
            elif isinstance(mapping_data, str):
                # 兼容结构：Key-Value 字符串
                product_name = mapping_data
                product_type = "未分类设备"
            
            # 显示识别结果
            if product_name != sku:
                print(f"\033[1;32m>>> 识别到产品名称: {product_name}\033[0m")
                print(f"\033[1;32m>>> 设备类型: {product_type}\033[0m")
        else:
            print(f"\033[1;32m>>> 未识别到对应的产品 \033[0m")

        # 问题类型映射
        issue_type_map = {
            "1": "软件",
            "2": "硬件",
            "3": "设备配置",
            "4": "固件烧录/更新",
            "5": "设备工作原理"
        }

        print("\n\033[1;36m=== 问题类型选择 ===\033[0m")
        for key, val in issue_type_map.items():
            # 黄色高亮数字
            print(f"  \033[1;33m[{key}]\033[0m {val}")
        print("\033[90m(直接输入数字选择，或输入自定义问题类型)\033[0m")

        type_input = input("\033[1m请输入问题类型序号/自定义类型:\033[0m ").strip()

        issue_type = issue_type_map.get(type_input, type_input)
        if issue_type != type_input:
            print(f"\033[1;32m>>> 已选择类型: {issue_type}\033[0m\n")
        else:
            print(f"\033[1;32m>>> 自定义问题类型: {issue_type}\033[0m\n")

        #issue_type = input("\033[1m请输入问题类型:\033[0m ").strip()

        contributor = input("\033[1m请输入贡献人名字:\033[0m ").strip()
        
        default_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        submit_time_input = input(f"\033[1m请输入提交时间 (默认: {default_time}):\033[0m ").strip()
        submit_time = submit_time_input if submit_time_input else default_time
        
        # 获取产品细节内容
        print("\n\033[93m------ 产品 FAQ / 技术细节录入 ------\033[0m")
        print("\033[90m提示：\n支持直接粘贴整段文本/代码\n输入结束后，请另起一行输入 'END' 并回车保存（不区分大小写）\n输入':u'撤销上一行输入\033[0m")
        overview = get_multiline_input("\033[1m请概述问题 / 描述技术要点: \033[0m")
        solution = get_multiline_input("\033[1m请输入相应的解决方案 / 补全技术细节: \033[0m")
        template = get_multiline_input("\033[1m请输入回答模版 (另起一行输入 'END' 并回车可跳过)\033[0m: ", is_optional=True)

        # 构建数据结构
        data = {
            "id": str(uuid.uuid4()), 
            # "schema_version": "v1.0",
            
            "metadata": {
                "product_sku": sku,
                "product_name": product_name,
                "product_category": product_type,
                "issue_category": issue_type,
                "contributor": contributor,
                "timestamp_human": submit_time,
                "timestamp_iso": datetime.datetime.now().isoformat(),
                # "source": "sensor_network_recorder"
            },
            
            "training_data": {
                "instruction": f"针对 {product_type} 的 {issue_type} 问题，请根据 input 中描述的问题内容给出 output 中提供的解决方案。",
                "input": overview,
                "output": solution
            },
            
            "extension": {
                "tags": [sku, product_name, product_type, issue_type, contributor],
                "verified": False, 
                "answer_template": template if template else None
            }
        }

        # 生成文件
        current_date = datetime.datetime.now().strftime("%Y%m%d")
        safe_contributor = get_valid_filename(contributor) or "Unknown"
        safe_sku = get_valid_filename(sku) or "NoSKU"

        # 提取 UUID 后四位
        uuid_suffix = data['id'][-4:]

        filename = f"{safe_sku}_{current_date}_{safe_contributor}_{uuid_suffix}.json"
        
        # 获取路径
        current_dir = os.getcwd()
        # 定义目标文件夹路径
        data_dir = os.path.join(current_dir, "data")
        
        # 如果文件夹不存在，则创建
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
            print(f"\033[92m[SYSTEM] Created directory: {data_dir}\033[0m")

        file_path = os.path.join(data_dir, filename)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        print("-" *  80)
        print("\033[92m[SUCCESS] JSON file is generated.\033[0m") 
        print(f"UUID: {data['id']}")

        # 显示映射结果
        if product_name != sku:
            print(f"Mapped Product: \033[35m{product_name}\033[0m") 

        # if template:
        #     print(f"Template:    \033[35mCaptured\033[0m") 

        print(f"Path: {file_path}")
        print("\n")

        # 自动执行合并
        merge_database(data['id'][-12:])
        
        print("-" * 80)

    except KeyboardInterrupt:
        print("\n\n\033[91m[ATTENTION] Process terminated by user.\033[0m") 
    except Exception as e:
        print(f"\n\033[91m[ERROR] Exception occurred: {e}\033[0m")

if __name__ == "__main__":
    main()
