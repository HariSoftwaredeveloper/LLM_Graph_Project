# Graph-Based Data Modeling and Query System

A comprehensive system that unifies fragmented Order-to-Cash business data into an interactive graph with conversational AI capabilities.

## Overview

This system transforms complex SAP Order-to-Cash data from multiple tables into a unified graph structure, allowing users to explore relationships and query the data using natural language. The solution combines graph visualization, intelligent query processing, and domain-specific AI assistance.

## Architecture

### Core Components

1. **Graph Construction Layer** (`graph_construction.py`)
   - Ingests JSONL dataset files
   - Creates nodes for business entities (Sales Orders, Deliveries, Billing Documents, etc.)
   - Establishes relationships between entities
   - Uses NetworkX for in-memory graph storage

2. **LLM Integration Layer** (`llm_integration.py`)
   - Integrates Google Gemini API for natural language processing
   - Translates user queries into structured graph operations
   - Implements domain-specific query classification
   - Enforces guardrails for business domain only

3. **Web Interface** (`app.py`, `templates/index.html`)
   - Flask-based web server with SocketIO for real-time communication
   - Interactive D3.js graph visualization
   - Conversational chat interface
   - RESTful API endpoints

### Data Model

#### Entity Types
- **SalesOrder**: Sales order headers
- **SalesOrderItem**: Individual sales order line items
- **Delivery**: Outbound delivery headers
- **DeliveryItem**: Delivery line items
- **BillingDocument**: Invoice/billing headers
- **BillingDocumentItem**: Billing line items
- **JournalEntry**: Accounting journal entries
- **Customer**: Business partners/customers
- **Product**: Materials/products

#### Relationships
- `contains_item`: Header to item relationships
- `belongs_to_customer`: Orders to customers
- `references_product`: Items to products
- `generates_journal_entry`: Billing to accounting

## Technology Stack

- **Backend**: Python 3.12, Flask, SocketIO
- **Graph Database**: NetworkX (in-memory)
- **AI/ML**: Google Gemini API
- **Frontend**: HTML5, JavaScript, D3.js, CSS3
- **Data Processing**: Pandas, JSONL
- **Visualization**: D3.js force-directed graph

## Installation and Setup

### Prerequisites
- Python 3.12+
- Google Gemini API key

### Installation Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd llm_graph_project
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Download the dataset**
   - Dataset is included in the `sap-order-to-cash-dataset` folder
   - Contains JSONL files for all business entities

4. **Set up environment variables**
   ```bash
   # Copy the example .env file and edit it
   cp .env.example .env
   
   # Edit .env file with your actual API key
   GEMINI_API_KEY=your-actual-gemini-api-key-here
   ```

5. **Install additional dependency**
   ```bash
   pip install python-dotenv
   ```

6. **Run the application**
   ```bash
   python run_app.py
   ```

7. **Access the application**
   - Open browser to `http://localhost:5000`
   - The graph will auto-load on page refresh

## Usage

### Graph Visualization
- **Load Graph**: Click "Load Graph" to visualize the entire dataset
- **Node Interaction**: Click nodes to view detailed information
- **Zoom and Pan**: Use mouse to navigate the graph
- **Toggle Labels**: Show/hide node labels with "Toggle Granular Overlay"
- **Minimize**: Collapse graph section for more chat space

### Conversational Queries

The system supports various types of queries:

#### 1. **Document Flow Tracing**
```
"Trace the full flow of billing document 90504248"
"Show me the complete flow for sales order 740506"
```

#### 2. **Aggregation Analysis**
```
"Which products are associated with the highest number of billing documents?"
"Find the top 5 most billed products"
```

#### 3. **Entity Search**
```
"Show me sales order 740506"
"Find journal entry for billing document 90504248"
"What are the details of delivery 80737721?"
```

#### 4. **Flow Analysis**
```
"Find sales orders that have incomplete flows"
"Show me orders without deliveries"
```

### Guardrails
The system is designed to only answer questions related to the Order-to-Cash dataset. Queries outside this domain will receive:
```
"This system is designed to answer questions related to the provided dataset only."
```

## API Endpoints

### REST API
- `GET /api/graph/stats` - Graph statistics
- `GET /api/graph/nodes` - All graph nodes
- `GET /api/graph/edges` - All graph edges
- `GET /api/graph/node/<node_id>` - Specific node details
- `POST /api/query` - Process natural language query
- `GET /api/flow/<document_id>` - Trace document flow

### WebSocket Events
- `connect` - Client connection
- `query` - Real-time query processing
- `response` - Query response
- `status` - System status updates

## Testing

### Run Graph Construction Test
```bash
python test_graph.py
```

### Run Query Processing Test
```bash
python test_queries.py
```

## Performance Characteristics

- **Graph Size**: Supports ~1,100+ nodes and ~950+ edges
- **Query Response**: Sub-second for most queries
- **Memory Usage**: ~50MB for full dataset
- **Visualization**: Optimized D3.js rendering with force simulation

## Architecture Decisions

### Graph Database Choice
**NetworkX** was chosen over traditional graph databases because:
- Simpler deployment (no external database required)
- Excellent Python integration
- Sufficient performance for dataset size
- Rich graph algorithms library

### LLM Integration Strategy
**Google Gemini 3.1 Flash Lite Preview** was selected for:
- Free tier availability
- Fast response times
- Strong natural language understanding
- Cost-effective for development
- Good context handling capabilities

### Frontend Architecture
**D3.js** for visualization because:
- Highly customizable graph rendering
- Excellent performance for force-directed layouts
- Rich interaction capabilities
- No external dependencies

### Query Processing Approach
**Hybrid approach** combining:
- Pattern matching for common query types
- LLM fallback for complex queries
- Domain-specific guardrails
- Structured error handling

## Limitations and Future Enhancements

### Current Limitations
- In-memory graph storage (not persistent)
- Limited to single dataset instance
- Basic relationship mapping
- No user authentication

### Potential Enhancements
- **Persistence**: Add Neo4j or similar for persistent storage
- **Advanced Analytics**: Graph clustering, path analysis
- **Real-time Updates**: Live data integration
- **Multi-tenancy**: Support multiple datasets/companies
- **Advanced UI**: More sophisticated visualization options

## File Structure

```
llm_graph_project/
├── app.py                          # Main Flask application
├── graph_construction.py            # Graph building logic
├── llm_integration.py              # LLM query processing
├── test_graph.py                   # Graph construction tests
├── test_queries.py                 # Query processing tests
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                  # Web interface
├── sap-order-to-cash-dataset/      # Dataset files
│   └── sap-o2c-data/
│       ├── sales_order_headers/
│       ├── billing_document_headers/
│       ├── journal_entry_items_...
│       └── ...
└── README.md                      # This file
```
output
![alt text](image.png)
![alt text](image-1.png)
## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is part of an assignment submission. Please contact the author for licensing information.

## Contact

For questions or support regarding this implementation, please refer to the assignment documentation or contact the development team.

---

**Note**: This system demonstrates the integration of graph databases, natural language processing, and web technologies to solve real-world business data challenges. The architecture is designed to be extensible and adaptable to similar domain-specific query systems.
