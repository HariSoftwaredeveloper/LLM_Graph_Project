from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import os
import json
from dotenv import load_dotenv
from graph_construction import GraphBuilder
from llm_integration import LLMQueryProcessor
import networkx as nx

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Configure SocketIO without eventlet
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global variables
graph_builder = None
llm_processor = None
graph_stats = None

def initialize_system():
    """Initialize the graph system"""
    global graph_builder, llm_processor, graph_stats
    
    # Path to the dataset
    data_path = os.path.join(os.getcwd(), 'sap-order-to-cash-dataset', 'sap-o2c-data')
    
    # Build the graph
    print("Building graph...")
    graph_builder = GraphBuilder(data_path)
    graph = graph_builder.build_graph()
    
    # Initialize LLM processor
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key or api_key == 'your-gemini-api-key-here':
        print("Warning: Valid GEMINI_API_KEY not found in .env file")
        print("Please set your Gemini API key in the .env file")
    
    llm_processor = LLMQueryProcessor(api_key, graph_builder)
    
    # Get graph statistics
    graph_stats = llm_processor.get_graph_statistics()
    
    print("System initialized successfully!")
    return graph_stats

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/graph/stats')
def get_graph_stats():
    """Get graph statistics"""
    if graph_stats:
        return jsonify(graph_stats)
    return jsonify({'error': 'Graph not initialized'})

@app.route('/api/graph/nodes')
def get_nodes():
    """Get all nodes for visualization"""
    if not graph_builder:
        return jsonify({'error': 'Graph not initialized'})
    
    nodes = []
    for node_id, node_data in graph_builder.graph.nodes(data=True):
        nodes.append({
            'id': node_id,
            'label': node_id,
            'type': node_data.get('entity_type', 'Unknown'),
            'data': node_data
        })
    
    return jsonify(nodes)

@app.route('/api/graph/edges')
def get_edges():
    """Get all edges for visualization"""
    if not graph_builder:
        return jsonify({'error': 'Graph not initialized'})
    
    edges = []
    for source, target, edge_data in graph_builder.graph.edges(data=True):
        edges.append({
            'source': source,
            'target': target,
            'relationship': edge_data.get('relationship', 'connected')
        })
    
    return jsonify(edges)

@app.route('/api/graph/node/<node_id>')
def get_node_info(node_id):
    """Get detailed information about a specific node"""
    if not graph_builder:
        return jsonify({'error': 'Graph not initialized'})
    
    node_info = graph_builder.get_node_info(node_id)
    return jsonify(node_info)

@app.route('/api/query', methods=['POST'])
def process_query():
    """Process user query"""
    if not llm_processor:
        return jsonify({'error': 'LLM processor not initialized'})
    
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({'error': 'No query provided'})
    
    result = llm_processor.process_query(query)
    return jsonify(result)

@app.route('/api/flow/<document_id>')
def trace_flow(document_id):
    """Trace document flow"""
    if not graph_builder:
        return jsonify({'error': 'Graph not initialized'})
    
    flow_result = graph_builder.trace_document_flow(document_id)
    return jsonify(flow_result)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print('Client connected')
    emit('status', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print('Client disconnected')

@socketio.on('query')
def handle_socket_query(data):
    """Handle real-time query via WebSocket"""
    query = data.get('query', '')
    
    if not llm_processor:
        emit('response', {'error': 'LLM processor not initialized'})
        return
    
    # Process the query
    result = llm_processor.process_query(query)
    
    # Send response back to client
    emit('response', result)

if __name__ == '__main__':
    # Initialize the system
    try:
        initialize_system()
        print("Starting Flask server...")
        socketio.run(app, debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"Error initializing system: {e}")
        print("Please make sure the dataset is available and GEMINI_API_KEY is set.")
