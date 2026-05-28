import xml.etree.ElementTree as ET
import sys
import copy

def merge_drawio(input_xml, output_xml):
    # This script merges all separate draw.io pages into the first one
    tree = ET.parse(input_xml)
    root = tree.getroot()
    
    # Check if there are multiple diagrams
    diagrams = root.findall('diagram')
    if len(diagrams) <= 1:
        print("Only one or zero diagrams found. Nothing to merge.")
        return

    main_diagram = diagrams[0]
    main_model = main_diagram.find('mxGraphModel')
    main_root = main_model.find('root')
    
    # We will offset the items from each subsequent diagram so they don't all overlap on top of each other.
    # However, the user wants the attributes connected directly to the entities in the main diagram.
    # In the main diagram (E-R关系图), the entities are already placed with IDs like 'E_Auth', 'E_User', etc.
    # In the sub-diagrams, the entities are also present with new IDs (like 'E_0', 'E_1') and attributes are connected to them.
    # Actually, if we look at the sub-diagram XML, the entity in page 0 is 'E_0' with value '用户'. In the main diagram it's 'E_User' with value '用户'.
    # We can match by value!
    
    # Step 1: Get mapping of value -> cell_id in main diagram for Entities
    main_entities = {}
    for cell in main_root.findall('mxCell'):
        val = cell.get('value')
        if val and cell.get('vertex') == '1': # it's a node
            # Remove any html formatting or extra spaces to match cleanly if needed, but here let's try direct match first
            main_entities[val] = cell.get('id')
    
    # Step 2: Iterate over other diagrams and extract attributes and edges
    # We will need to map the sub-diagram's entity ID to the main diagram's entity ID.
    
    max_id = 10000 # To avoid ID conflicts when merging
    
    # We also need to adjust coordinates of attributes so they surround the main entity nicely
    import math
    
    for diag in diagrams[1:]:
        diag_model = diag.find('mxGraphModel')
        diag_root = diag_model.find('root')
        
        # Find the main entity in this sub-diagram
        # Usually it's the one that matches an entity in main_diagram
        sub_entity_id = None
        main_target_id = None
        main_target_x = 0
        main_target_y = 0
        
        # Let's find all cells in sub-diagram
        cells = diag_root.findall('mxCell')
        
        for cell in cells:
            val = cell.get('value')
            if val in main_entities:
                sub_entity_id = cell.get('id')
                main_target_id = main_entities[val]
                
                # Find its coordinate in main diagram
                main_target_cell = main_root.find(f"./mxCell[@id='{main_target_id}']")
                if main_target_cell is not None:
                    geom = main_target_cell.find('mxGeometry')
                    if geom is not None:
                        main_target_x = float(geom.get('x', 0))
                        main_target_y = float(geom.get('y', 0))
                break
        
        if not sub_entity_id or not main_target_id:
            continue # Could not match
        
        # Now, gather all other nodes (attributes) and edges connected to sub_entity_id
        # We need to map old sub_id -> new_id
        id_map = {sub_entity_id: main_target_id, '0': '0', '1': '1'}
        
        attributes = []
        edges = []
        
        for cell in cells:
            cell_id = cell.get('id')
            if cell_id in ['0', '1', sub_entity_id]:
                continue # Skip default layers and the entity itself
                
            new_id = str(max_id)
            max_id += 1
            id_map[cell_id] = new_id
            
            # check if it's an edge
            if cell.get('edge') == '1':
                edges.append((cell, new_id))
            elif cell.get('vertex') == '1':
                attributes.append((cell, new_id))
        
        # Now we arrange attributes radially around main_target_x, main_target_y
        num_attrs = len(attributes)
        if num_attrs == 0:
            continue
            
        radius = 120 # distance from center
        angle_step = 2 * math.pi / num_attrs
        current_angle = 0
        
        for i, (attr_cell, new_id) in enumerate(attributes):
            new_attr = copy.deepcopy(attr_cell)
            new_attr.set('id', new_id)
            new_attr.set('parent', '1')
            
            geom = new_attr.find('mxGeometry')
            if geom is not None:
                # new coordinates
                nx = main_target_x + radius * math.cos(current_angle)
                ny = main_target_y + radius * math.sin(current_angle)
                geom.set('x', str(nx))
                geom.set('y', str(ny))
            
            main_root.append(new_attr)
            current_angle += angle_step
            
        for edge_cell, new_id in edges:
            new_edge = copy.deepcopy(edge_cell)
            new_edge.set('id', new_id)
            new_edge.set('parent', '1')
            
            source = new_edge.get('source')
            target = new_edge.get('target')
            if source in id_map: new_edge.set('source', id_map[source])
            if target in id_map: new_edge.set('target', id_map[target])
            
            main_root.append(new_edge)
            
    # Keep only the first diagram
    for diag in diagrams[1:]:
        root.remove(diag)
        
    tree.write(output_xml, encoding='utf-8', xml_declaration=True)
    print("Merge complete!")

if __name__ == '__main__':
    merge_drawio(sys.argv[1], sys.argv[2])
