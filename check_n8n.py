import json

with open('/Users/a7wwiri/Private_Repo/m8m_flows/vibe_coding_dach_research_v3.json', 'r') as f:
    data = json.load(f)

connections = data.get('connections', {})
nodes = {n['name']: n for n in data.get('nodes', [])}

print("Nodes found:", len(nodes))

# Check "Add Video ID to Comments" node exists
if "Add Video ID to Comments" in nodes:
    print("SUCCESS: 'Add Video ID to Comments' node found.")
else:
    print("ERROR: 'Add Video ID to Comments' node NOT found.")

# Check inputs to "Add Video ID to Comments"
inputs_to_add_id = []
for source_node, outputs in connections.items():
    if source_node in connections:
        for output_type, wires in connections[source_node].items():
            for wire in wires:
                for connection in wire:
                     if connection['node'] == "Add Video ID to Comments":
                        inputs_to_add_id.append(source_node)

print(f"Inputs to 'Add Video ID to Comments': {inputs_to_add_id} (Expected: ['Fetch Video Comments'])")

# Check inputs to "Merge Comments + Video"
inputs_to_final_merge = []
for source_node, outputs in connections.items():
    if source_node in connections:
        for output_type, wires in connections[source_node].items():
            for wire in wires:
                for connection in wire:
                    if connection['node'] == "Merge Comments + Video":
                         inputs_to_final_merge.append((source_node, connection.get('index', 0)))

print(f"Inputs to 'Merge Comments + Video': {inputs_to_final_merge}")
print("Expected: [('Add Video ID to Comments', 0), ('Merge Video + Stats', 1)] (Order may vary)")

