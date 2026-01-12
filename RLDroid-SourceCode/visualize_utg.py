import re
import os
import sys
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib import font_manager
import matplotlib.patches as mpatches

def parse_utg_info(file_path):
    """解析utg_info.txt文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取统计信息
    stats_match = re.search(r'节点数量 \(States\): (\d+)\n边数量 \(Transitions\): (\d+)\n实际执行步数: (\d+)', content)
    if stats_match:
        num_states = int(stats_match.group(1))
        num_transitions = int(stats_match.group(2))
        num_steps = int(stats_match.group(3))
    else:
        return None, None, None
    
    # 提取节点信息
    nodes = {}
    node_pattern = r'节点 (\d+): (.+?)\n  可执行事件数: (\d+)'
    for match in re.finditer(node_pattern, content):
        node_id = int(match.group(1))
        activity = match.group(2)
        event_count = int(match.group(3))
        nodes[node_id] = {
            'activity': activity,
            'event_count': event_count
        }
    
    # 提取边信息
    edges = []
    edge_pattern = r'边 \d+: 节点 (\d+) -> 节点 (\d+)\n  源Activity: (.+?)\n  目标Activity: (.+?)\n  事件类型: (.+?)\n'
    for match in re.finditer(edge_pattern, content):
        src = int(match.group(1))
        tgt = int(match.group(2))
        event_type = match.group(5)
        edges.append({
            'source': src,
            'target': tgt,
            'event_type': event_type
        })
    
    # 提取步骤到节点的映射
    step_to_node = {}
    step_pattern = r'第 (\d+) 步 \(\d+\.png\) -> 节点 (\d+)'
    for match in re.finditer(step_pattern, content):
        step = int(match.group(1))
        node_id = int(match.group(2))
        step_to_node[step] = node_id
    
    return {
        'num_states': num_states,
        'num_transitions': num_transitions,
        'num_steps': num_steps,
        'nodes': nodes,
        'edges': edges,
        'step_to_node': step_to_node
    }

def visualize_utg(data, output_path):
    """生成UTG可视化图形"""
    # 创建有向图
    G = nx.DiGraph()
    
    # 添加节点
    for node_id, node_info in data['nodes'].items():
        # 简化Activity名称显示
        activity = node_info['activity']
        if activity.startswith('.'):
            activity_short = activity
        else:
            # 只显示最后一部分
            parts = activity.split('.')
            activity_short = '.' + parts[-1] if len(parts) > 1 else activity
        
        G.add_node(node_id, 
                   activity=activity_short,
                   event_count=node_info['event_count'])
    
    # 添加边（统计重复边）
    edge_count = {}
    for edge in data['edges']:
        src = edge['source']
        tgt = edge['target']
        key = (src, tgt)
        edge_count[key] = edge_count.get(key, 0) + 1
    
    for (src, tgt), count in edge_count.items():
        G.add_edge(src, tgt, weight=count)
    
    # 设置图形大小
    plt.figure(figsize=(20, 16))
    
    # 使用层次布局
    try:
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    except:
        pos = nx.shell_layout(G)
    
    # 绘制节点
    # 根据可执行事件数量设置节点大小
    node_sizes = []
    node_colors = []
    for node_id in G.nodes():
        event_count = data['nodes'][node_id]['event_count']
        node_sizes.append(min(3000, 500 + event_count * 30))
        
        # 根据访问次数着色（被访问越多，颜色越深）
        visit_count = sum(1 for step, nid in data['step_to_node'].items() if nid == node_id)
        if visit_count == 0:
            node_colors.append('#E8E8E8')  # 未访问 - 浅灰色
        elif visit_count <= 2:
            node_colors.append('#AED6F1')  # 访问1-2次 - 浅蓝色
        elif visit_count <= 5:
            node_colors.append('#5DADE2')  # 访问3-5次 - 蓝色
        elif visit_count <= 10:
            node_colors.append('#3498DB')  # 访问6-10次 - 深蓝色
        else:
            node_colors.append('#2874A6')  # 访问10次以上 - 最深蓝色
    
    nx.draw_networkx_nodes(G, pos, 
                          node_size=node_sizes,
                          node_color=node_colors,
                          alpha=0.9,
                          linewidths=2,
                          edgecolors='#2C3E50')
    
    # 绘制边
    # 区分自环和普通边
    self_loops = [(u, v) for u, v in G.edges() if u == v]
    normal_edges = [(u, v) for u, v in G.edges() if u != v]
    
    # 绘制普通边
    edge_weights = [G[u][v]['weight'] for u, v in normal_edges]
    max_weight = max(edge_weights) if edge_weights else 1
    edge_widths = [1 + 3 * (w / max_weight) for w in edge_weights]
    
    nx.draw_networkx_edges(G, pos, 
                          edgelist=normal_edges,
                          width=edge_widths,
                          alpha=0.6,
                          edge_color='#34495E',
                          arrows=True,
                          arrowsize=15,
                          arrowstyle='->',
                          connectionstyle='arc3,rad=0.1')
    
    # 绘制自环
    if self_loops:
        self_loop_weights = [G[u][v]['weight'] for u, v in self_loops]
        self_loop_widths = [1 + 3 * (w / max_weight) for w in self_loop_weights]
        nx.draw_networkx_edges(G, pos,
                              edgelist=self_loops,
                              width=self_loop_widths,
                              alpha=0.6,
                              edge_color='#E74C3C',
                              arrows=True,
                              arrowsize=15,
                              arrowstyle='->',
                              connectionstyle='arc3,rad=0.9')
    
    # 绘制节点标签
    labels = {}
    for node_id in G.nodes():
        activity = data['nodes'][node_id]['activity']
        visit_count = sum(1 for step, nid in data['step_to_node'].items() if nid == node_id)
        labels[node_id] = f"{node_id}\n{activity}\n访问:{visit_count}次"
    
    nx.draw_networkx_labels(G, pos, labels, 
                           font_size=7,
                           font_weight='bold',
                           font_color='#2C3E50')
    
    # 添加标题和图例
    plt.title(f'UTG可视化图\n节点数: {data["num_states"]} | 边数: {data["num_transitions"]} | 执行步数: {data["num_steps"]}',
              fontsize=16, fontweight='bold', pad=20)
    
    # 创建图例
    legend_elements = [
        mpatches.Patch(facecolor='#E8E8E8', edgecolor='#2C3E50', label='未访问'),
        mpatches.Patch(facecolor='#AED6F1', edgecolor='#2C3E50', label='访问1-2次'),
        mpatches.Patch(facecolor='#5DADE2', edgecolor='#2C3E50', label='访问3-5次'),
        mpatches.Patch(facecolor='#3498DB', edgecolor='#2C3E50', label='访问6-10次'),
        mpatches.Patch(facecolor='#2874A6', edgecolor='#2C3E50', label='访问10次以上'),
        mpatches.Patch(facecolor='white', edgecolor='#34495E', label='状态转换'),
        mpatches.Patch(facecolor='white', edgecolor='#E74C3C', label='自环转换')
    ]
    plt.legend(handles=legend_elements, loc='upper left', fontsize=10)
    
    plt.axis('off')
    plt.tight_layout()
    
    # 保存图形
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"UTG可视化图已保存到: {output_path}")
    
    # 生成HTML交互式版本
    html_output = output_path.replace('.png', '.html')
    generate_html_visualization(data, html_output)
    
    plt.close()

def generate_html_visualization(data, output_path):
    """生成HTML交互式可视化"""
    output_dir = os.path.dirname(output_path)
    
    # 为每个节点找到对应的第一张截图
    node_to_first_step = {}
    for step in sorted(data['step_to_node'].keys()):
        node_id = data['step_to_node'][step]
        if node_id not in node_to_first_step:
            node_to_first_step[node_id] = step
    
    # 创建节点和边的数据
    nodes_data = []
    for node_id, node_info in data['nodes'].items():
        visit_count = sum(1 for step, nid in data['step_to_node'].items() if nid == node_id)
        
        # 获取节点对应的截图路径
        if node_id in node_to_first_step:
            step_num = node_to_first_step[node_id]
            image_path = f"{step_num}.png"
        else:
            image_path = None
        
        node_data = {
            'id': node_id,
            'label': f"节点{node_id}\n访问{visit_count}次",
            'title': f"<b>节点 {node_id}</b><br>Activity: {node_info['activity']}<br>事件数: {node_info['event_count']}<br>访问次数: {visit_count}",
        }
        
        if image_path:
            node_data['shape'] = 'image'
            node_data['image'] = image_path
            node_data['size'] = 30
        else:
            node_data['shape'] = 'dot'
            node_data['value'] = visit_count + 1
            
        nodes_data.append(node_data)
    
    edges_data = []
    edge_count = {}
    for edge in data['edges']:
        key = (edge['source'], edge['target'])
        edge_count[key] = edge_count.get(key, 0) + 1
    
    for (src, tgt), count in edge_count.items():
        edges_data.append({
            'from': src,
            'to': tgt,
            'value': count,
            'title': f"转换次数: {count}"
        })
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>UTG交互式可视化</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        #info {{
            background-color: white;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        #mynetwork {{
            width: 100%;
            height: 800px;
            border: 1px solid #ddd;
            background-color: white;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2C3E50;
            margin: 0 0 10px 0;
        }}
        .stats {{
            color: #7F8C8D;
            font-size: 14px;
        }}
        .controls {{
            margin-top: 10px;
        }}
        button {{
            padding: 8px 16px;
            margin-right: 10px;
            background-color: #3498DB;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }}
        button:hover {{
            background-color: #2874A6;
        }}
    </style>
</head>
<body>
    <div id="info">
        <h1>UTG交互式可视化图（使用实际截图）</h1>
        <div class="stats">
            节点数: {data['num_states']} | 边数: {data['num_transitions']} | 执行步数: {data['num_steps']}
        </div>
        <div class="controls">
            <button onclick="fitNetwork()">适应窗口</button>
            <button onclick="resetZoom()">重置缩放</button>
            <span style="color: #7F8C8D; margin-left: 20px;">提示: 点击节点查看详情，拖动节点可调整布局，滚轮缩放</span>
        </div>
    </div>
    <div id="mynetwork"></div>

    <script type="text/javascript">
        var nodes = new vis.DataSet({nodes_data});
        var edges = new vis.DataSet({edges_data});

        var container = document.getElementById('mynetwork');
        var data = {{
            nodes: nodes,
            edges: edges
        }};
        var options = {{
            nodes: {{
                borderWidth: 2,
                borderWidthSelected: 4,
                color: {{
                    border: '#2C3E50',
                    background: '#ECF0F1',
                    highlight: {{
                        border: '#E74C3C',
                        background: '#F8B739'
                    }}
                }},
                font: {{
                    size: 14,
                    face: 'Arial',
                    color: '#2C3E50',
                    bold: {{
                        color: '#2C3E50'
                    }}
                }},
                shapeProperties: {{
                    useBorderWithImage: true
                }}
            }},
            edges: {{
                arrows: 'to',
                smooth: {{
                    type: 'dynamic',
                    roundness: 0.5
                }},
                color: {{
                    color: '#848484',
                    highlight: '#2B7CE9',
                    hover: '#2B7CE9'
                }},
                width: 1,
                scaling: {{
                    min: 1,
                    max: 5
                }}
            }},
            physics: {{
                enabled: false  // 禁用物理引擎，节点保持静止
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 100,
                navigationButtons: true,
                keyboard: true
            }},
            layout: {{
                improvedLayout: true
            }}
        }};
        
        var network = new vis.Network(container, data, options);
        
        // 初始化时自动适应视图
        setTimeout(function() {{
            network.fit({{
                animation: {{
                    duration: 500,
                    easingFunction: "easeInOutQuad"
                }}
            }});
        }}, 100);
        
        // 添加交互功能
        network.on("click", function(params) {{
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                console.log("Clicked node:", nodeId);
                
                // 高亮显示相邻节点
                var connectedNodes = network.getConnectedNodes(nodeId);
                var allNodes = nodes.get({{ returnType: "Object" }});
                
                for (var id in allNodes) {{
                    if (id == nodeId) {{
                        allNodes[id].borderWidth = 4;
                    }} else if (connectedNodes.indexOf(parseInt(id)) !== -1) {{
                        allNodes[id].borderWidth = 3;
                    }} else {{
                        allNodes[id].borderWidth = 1;
                    }}
                }}
            }}
        }});
        
        network.on("doubleClick", function(params) {{
            if (params.nodes.length > 0) {{
                // 双击节点时在新窗口打开对应截图
                var nodeId = params.nodes[0];
                var nodeData = nodes.get(nodeId);
                if (nodeData.image) {{
                    window.open(nodeData.image, '_blank');
                }}
            }}
        }});
        
        // 工具函数
        function fitNetwork() {{
            network.fit({{
                animation: {{
                    duration: 1000,
                    easingFunction: "easeInOutQuad"
                }}
            }});
        }}
        
        function resetZoom() {{
            network.moveTo({{
                scale: 1.0,
                animation: {{
                    duration: 500,
                    easingFunction: "easeInOutQuad"
                }}
            }});
        }}
    </script>
</body>
</html>"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"HTML交互式可视化已保存到: {output_path}")

def main(utg_file_path=None):
    """
    生成UTG可视化
    
    参数:
        utg_file_path: utg_info.txt文件的完整路径，如果为None则提示用户输入
    """
    # 获取utg_info.txt文件路径
    if utg_file_path is None:
        if len(sys.argv) > 1:
            utg_file = sys.argv[1]
        else:
            print("=" * 60)
            print("UTG可视化工具")
            print("=" * 60)
            print("\n请输入utg_info.txt文件的路径:")
            print("示例: bak\\美团\\utg_info.txt")
            print("或直接按Enter使用最近的task目录\n")
            
            user_input = input("路径: ").strip()
            
            if user_input:
                utg_file = user_input
            else:
                # 默认查找最近的task目录
                tasks_dir = "tasks"
                if os.path.exists(tasks_dir):
                    task_folders = [f for f in os.listdir(tasks_dir) if os.path.isdir(os.path.join(tasks_dir, f))]
                    if task_folders:
                        latest_task = sorted(task_folders)[-1]
                        utg_file = os.path.join(tasks_dir, latest_task, "utg_info.txt")
                        print(f"使用最近的task目录: {utg_file}")
                    else:
                        print("未找到task目录")
                        return
                else:
                    print("tasks目录不存在")
                    return
    else:
        utg_file = utg_file_path
    
    if not os.path.exists(utg_file):
        print(f"文件不存在: {utg_file}")
        return
    
    print(f"正在解析: {utg_file}")
    data = parse_utg_info(utg_file)
    
    if data is None:
        print("解析文件失败")
        return
    
    print(f"成功解析 - 节点数: {data['num_states']}, 边数: {data['num_transitions']}, 步数: {data['num_steps']}")
    
    # 生成可视化图形
    output_dir = os.path.dirname(utg_file)
    output_png = os.path.join(output_dir, "utg_visualization.png")
    
    print("正在生成可视化图形...")
    visualize_utg(data, output_png)
    
    print("\n可视化完成！")
    print(f"- PNG图片: {output_png}")
    print(f"- HTML交互式: {output_png.replace('.png', '.html')}")

if __name__ == "__main__":
    # 方式1: 直接在代码中指定路径（修改下面的路径）
    utg_file_path = r"bak\\点评2\\utg_info.txt"  # 在这里修改你的utg_info.txt路径
    
    # 方式2: 设置为None，运行时手动输入路径
    # utg_file_path = None
    
    main(utg_file_path)
