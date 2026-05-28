import xml.etree.ElementTree as ET
import math

entities = {
    "用户": ["id", "用户名", "密码哈希", "真实姓名", "电话", "邮箱", "角色", "是否启用", "版本号"],
    "技术人员": ["id", "user_id", "技术评级", "主攻方向", "信誉分", "总接单数", "完成数", "平均评分", "个人简介", "是否空闲"],
    "订单": ["id", "标题", "详细描述", "需求类型", "难度", "订单状态", "客户预算", "客户ID", "派发员ID", "截止日期", "版本号"],
    "技能标签": ["id", "技能名称", "技能分类", "创建时间"],
    "技能关联": ["id", "tech_id", "skill_id", "熟练度", "创建时间"],
    "技能需求": ["id", "order_id", "skill_id", "是否硬性要求"],
    "订单分配记录": ["id", "order_id", "tech_id", "分配状态", "管理员打分", "拒接理由", "版本号", "派发时间"],
    "操作日志": ["id", "order_id", "操作人ID", "执行动作", "备注"],
    "订单附件": ["id", "order_id", "上传者ID", "文件名", "文件路径", "附件类型"]
}

def create_page(entity_name, attributes, page_id, page_index):
    # Diagram container
    diagram = ET.Element("diagram", {"id": page_id, "name": f"第 {page_index} 页"})
    model = ET.SubElement(diagram, "mxGraphModel", {
        "dx": "883", "dy": "585", "grid": "1", "gridSize": "10", 
        "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1", 
        "fold": "1", "page": "1", "pageScale": "1", "pageWidth": "827", "pageHeight": "1169", "math": "0", "shadow": "0"
    })
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
    
    # Entity Node
    center_x = 400
    center_y = 600
    entity_id = f"entity_{page_index}"
    entity_cell = ET.SubElement(root, "mxCell", {
        "id": entity_id,
        "value": entity_name,
        "style": "rounded=0;whiteSpace=wrap;html=1;fillColor=#dae8fc;strokeColor=#6c8ebf;strokeWidth=2;fontStyle=1;fontSize=14;",
        "vertex": "1",
        "parent": "1"
    })
    ET.SubElement(entity_cell, "mxGeometry", {"x": str(center_x), "y": str(center_y), "width": "120", "height": "40", "as": "geometry"})
    
    # Attributes
    num_attrs = len(attributes)
    radius = 200
    # angles from pi to 0 (left to right above the entity)
    # let's do from 170 degrees to 10 degrees
    start_angle = math.pi * 0.95
    end_angle = math.pi * 0.05
    
    for i, attr in enumerate(attributes):
        attr_id = f"attr_{page_index}_{i}"
        edge_id = f"edge_{page_index}_{i}"
        
        # calculate position
        if num_attrs == 1:
            angle = math.pi / 2
        else:
            angle = start_angle - i * (start_angle - end_angle) / (num_attrs - 1)
            
        attr_x = center_x + 60 + radius * math.cos(angle) - 45 # 60 is half width of entity, 45 is half width of attr
        attr_y = center_y - radius * math.sin(angle)
        
        style = "ellipse;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#666666;"
        if attr == "id":
            attr = "<u>id</u>"
            style = "ellipse;whiteSpace=wrap;html=1;fillColor=#fff2cc;strokeColor=#d6b656;strokeWidth=2;fontStyle=5;"
            
        attr_cell = ET.SubElement(root, "mxCell", {
            "id": attr_id,
            "value": attr,
            "style": style,
            "vertex": "1",
            "parent": "1"
        })
        ET.SubElement(attr_cell, "mxGeometry", {"x": str(attr_x), "y": str(attr_y), "width": "90", "height": "40", "as": "geometry"})
        
        # Edge
        edge_cell = ET.SubElement(root, "mxCell", {
            "id": edge_id,
            "style": "endArrow=none;html=1;strokeColor=#666666;strokeWidth=1.5;edgeStyle=none;",
            "edge": "1",
            "parent": "1",
            "source": entity_id,
            "target": attr_id
        })
        ET.SubElement(edge_cell, "mxGeometry", {"relative": "1", "as": "geometry"})
        
    return diagram

def main():
    tree = ET.parse(r"d:\waibao\docs\1.drawio")
    root_file = tree.getroot()
    
    # Keep only the first diagram (Overall ER)
    diagrams = root_file.findall("diagram")
    for diag in diagrams[1:]:
        root_file.remove(diag)
        
    # Append separated attribute diagrams
    page_index = 2
    for entity_name, attrs in entities.items():
        page_id = f"page_entity_{page_index}"
        diag = create_page(entity_name, attrs, page_id, page_index)
        root_file.append(diag)
        page_index += 1
        
    tree.write(r"d:\waibao\docs\outsource_er.drawio", encoding="utf-8", xml_declaration=True)
    print("Done")

if __name__ == "__main__":
    main()
