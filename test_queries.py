#!/usr/bin/env python3

import os
import sys
from dotenv import load_dotenv
from graph_construction import GraphBuilder
from llm_integration import LLMQueryProcessor

def test_query_processing():
    """Test the query processing system"""
    
    # Load environment variables
    load_dotenv()
    
    # Path to the dataset
    data_path = os.path.join(os.getcwd(), 'sap-order-to-cash-dataset', 'sap-o2c-data')
    
    print("Starting query processing test...")
    
    try:
        # Initialize graph builder
        graph_builder = GraphBuilder(data_path)
        graph = graph_builder.build_graph()
        
        # Initialize LLM processor
        api_key = os.environ.get('GEMINI_API_KEY')
        llm_processor = LLMQueryProcessor(api_key, graph_builder)
        
        # Test queries from requirements
        test_queries = [
            "Which products are associated with the highest number of billing documents?",
            "Trace the full flow of billing document 90504248",
            "Find sales orders that have incomplete flows",
            "Show me sales order 740506",
            "Find journal entry for billing document 90504248",
            "What is the weather today?",  # Should be out of scope
            "Tell me a story"  # Should be out of scope
        ]
        
        print("\nTesting query processing:")
        print("=" * 50)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\nTest {i}: {query}")
            print("-" * 30)
            
            result = llm_processor.process_query(query)
            
            print(f"Type: {result['type']}")
            print(f"Success: {result['success']}")
            print(f"Answer: {result['answer'][:200]}{'...' if len(result['answer']) > 200 else ''}")
            
        print("\n" + "=" * 50)
        print("Query processing test completed!")
        
        # Test graph statistics
        stats = llm_processor.get_graph_statistics()
        print(f"\nGraph Statistics:")
        print(f"Total nodes: {stats['total_nodes']}")
        print(f"Total edges: {stats['total_edges']}")
        
        return True
        
    except Exception as e:
        print(f"Error during query processing test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_query_processing()
    sys.exit(0 if success else 1)
