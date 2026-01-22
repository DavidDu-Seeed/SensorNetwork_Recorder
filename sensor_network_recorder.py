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
 * Version:  alpha 0.0.1
 * Description: Implements structured JSON serialization for downstream 
 *              vector database injection.
 */\033[0m
"""
    # 打印日志
    for line in header_info.strip().split('\n'):
        print(line)
        # time.sleep(0.05)
    print("\n")

def main():
    print_startup_logo()

    print(">>> 感谢您对 SensorNetwork 产品线的贡献 \n")
    print(">>> 按 Ctrl+C 可随时退出 \n")
    print("\033[93m------ 开始录入元数据 ------\033[0m\n")
    
    try:
        sku = input("\033[1m请输入产品SKU:\033[0m ").strip()

        # 问题类型映射
        issue_type_map = {
            "1": "软件问题",
            "2": "硬件问题",
            "3": "设备配置问题",
            "4": "固件烧录/更新",
            "5": "设备工作原理"
        }

        print("\n\033[1;36m=== 问题类型选择 ===\033[0m")
        for key, val in issue_type_map.items():
            # 黄色高亮数字
            print(f"  \033[1;33m[{key}]\033[0m {val}")
        print("\033[90m(直接输入数字选择，或输入自定义问题类型)\033[0m")

        type_input = input("\033[1m请输入问题类型序号:\033[0m ").strip()

        issue_type = issue_type_map.get(type_input, type_input)
        print(f"\033[32m>>> 已选择类型: {issue_type}\033[0m\n")

        #issue_type = input("\033[1m请输入问题类型:\033[0m ").strip()

        contributor = input("\033[1m请输入贡献人名字:\033[0m ").strip()
        
        default_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        submit_time_input = input(f"\033[1m请输入提交时间 (默认: {default_time}):\033[0m ").strip()
        submit_time = submit_time_input if submit_time_input else default_time
        
        # 获取产品细节内容
        print("\n\033[93m------ 产品 FAQ / 技术细节录入 ------\033[0m")
        overview = input("请概述问题 / 描述技术要点: \n").strip()
        solution = input("请输入相应的解决方案 / 补全技术细节: \n").strip()
        template = input("请输入回答模版 \033[2m(回车跳过)\033[0m: ").strip()

        # 构建数据结构
        data = {
            "id": str(uuid.uuid4()), 
            # "schema_version": "v1.0",
            
            "metadata": {
                "product_sku": sku,
                "category": issue_type,
                "contributor": contributor,
                "timestamp_human": submit_time,
                "timestamp_iso": datetime.datetime.now().isoformat(),
                # "source": "sensor_network_recorder"
            },
            
            "training_data": {
                "instruction": f"针对 {sku} 的 {issue_type} 问题，请分析以下情况并给出解决方案。",
                "input": overview,
                "output": solution
            },
            
            "extension": {
                "tags": [sku, issue_type, contributor],
                "verified": False, 
                "answer_template": template if template else None
            }
        }

        # 生成文件
        current_date = datetime.datetime.now().strftime("%Y%m%d")
        safe_contributor = get_valid_filename(contributor) or "Unknown"
        safe_sku = get_valid_filename(sku) or "NoSKU"

        filename = f"{safe_sku}_{current_date}_{safe_contributor}.json"
        
        # 获取路径
        current_dir = os.getcwd()
        file_path = os.path.join(current_dir, filename)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

        print("-" * 40)
        print("\033[92m[SUCCESS] JSON file is generated.\033[0m") 
        print(f"UUID: {data['id']}")
        print(f"Path: {file_path}")
        print("-" * 40)

    except KeyboardInterrupt:
        print("\n\n\033[91m[ATTENTION] Process terminated by user.\033[0m") 
    except Exception as e:
        print(f"\n\033[91m[ERROR] Exception occurred: {e}\033[0m")

if __name__ == "__main__":
    main()
