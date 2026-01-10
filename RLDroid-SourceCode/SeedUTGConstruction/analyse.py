import os
import json

def analyse_all(dir_path):
    """分析指定目录下的所有任务文件"""
    results = {}
    for root, dirs, files in os.walk(dir_path):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                app_name = os.path.splitext(file)[0]
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    nodeCount = data['nodeCount'] if 'nodeCount' in data else 0
                    edgeCount = data['edgeCount'] if 'edgeCount' in data else 0
                    results[app_name] = {
                        'nodeCount': nodeCount,
                        'edgeCount': edgeCount
                    }
    return results
    

def write_excel(data, excel_file_path):
    """将数据写入Excel文件"""
    import pandas as pd
    df = pd.DataFrame.from_dict(data, orient='index')
    df.to_excel(excel_file_path)

if __name__ == "__main__":
    task_dir = "bak\\task_2026-01-05_21-12-20"
    results = analyse_all(task_dir)
    excel_file_path = 'analysis_results.xlsx'
    write_excel(results, excel_file_path)
    print(f"分析结果已写入: {excel_file_path}")