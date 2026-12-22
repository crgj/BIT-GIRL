import bpy
for m in bpy.data.materials:
 if m.node_tree:
    print('M:',m.name,'nodes',len(m.node_tree.nodes),[(o.type,getattr(o,'attribute_name',''),getattr(o,'layer_name','')) for o in m.node_tree.nodes if o.type in ['ATTRIBUTE','VERTEX_COLOR','TEX_IMAGE','UVMAP','GROUP']][:10],[(n.from_socket.name,n.to_socket.name) for n in m.node_tree.links if n.from_node.type=='TEX_COORD'][:3],flush=True)
