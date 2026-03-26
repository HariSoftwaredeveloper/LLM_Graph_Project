#!/usr/bin/env python3

import os
import sys
from graph_construction import GraphBuilder

def test_graph_construction():
    """Test the graph construction with sample data"""
    
    # Path to the dataset
    data_path = os.path.join(os.getcwd(), 'sap-order-to-cash-dataset', 'sap-o2c-data')
    
    if not os.path.exists(data_path):
        print(f"Error: Dataset path not found: {data_path}")
        return False
    
    print("Starting graph construction test...")
    print(f"Data path: {data_path}")
    
    try:
        # Initialize graph builder
        graph_builder = GraphBuilder(data_path)
        
        # Build the graph
        graph = graph_builder.build_graph()
        
        # Print statistics
        print(f"\nGraph Statistics:")
        print(f"Total nodes: {graph.number_of_nodes()}")
        print(f"Total edges: {graph.number_of_edges()}")
        
        # Count nodes by entity type
        entity_counts = {}
        for node_id, node_data in graph.nodes(data=True):
            entity_type = node_data.get('entity_type', 'Unknown')
            entity_counts[entity_type] = entity_counts.get(entity_type, 0) + 1
        
        print("\nEntity Types:")
        for entity_type, count in sorted(entity_counts.items()):
            print(f"  {entity_type}: {count}")
        
        # Test some sample queries
        print("\nTesting sample operations:")
        
        # Find sales orders
        sales_orders = graph_builder.find_nodes_by_type('SalesOrder')
        print(f"Found {len(sales_orders)} sales orders")
        if sales_orders:
            first_so = sales_orders[0]
            so_info = graph_builder.get_node_info(first_so)
            print(f"First sales order: {first_so}")
            print(f"  Connections: {so_info.get('connection_count', 0)}")
        
        # Test document flow tracing
        if sales_orders:
            so_number = sales_orders[0].split('_')[1]  # Extract document number
            flow_result = graph_builder.trace_document_flow(so_number)
            print(f"\nFlow trace for {so_number}:")
            print(f"  Steps found: {len(flow_result['flow'])}")
            
            for step in flow_result['flow'][:3]:  # Show first 3 steps
                node_data = step['data']
                entity_type = node_data.get('entity_type', 'Unknown')
                doc_id = (node_data.get('sales_order') or 
                         node_data.get('delivery_document') or 
                         node_data.get('billing_document') or 
                         node_data.get('accounting_document') or 'N/A')
                print(f"    {entity_type}: {doc_id}")
        
        print("\nGraph construction test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error during graph construction: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_graph_construction()
    sys.exit(0 if success else 1)
