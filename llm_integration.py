
import requests
import os
import re
import json
from typing import Dict, List, Any, Optional
from graph_construction import GraphBuilder

class LLMQueryProcessor:
    def __init__(self, api_key: str, graph_builder: GraphBuilder):
        self.api_key = api_key
        self.model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
        self.gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        self.graph_builder = graph_builder
        self.graph = graph_builder.graph
        
        # System prompt for domain-specific queries
        self.system_prompt = """
        You are an AI assistant specialized in analyzing Order-to-Cash business processes.
        You can only answer questions related to the provided dataset which includes:
        - Sales Orders and Sales Order Items
        - Deliveries and Delivery Items  
        - Billing Documents and Billing Items
        - Journal Entries
        - Customers/Business Partners
        - Products/Materials
        
        You must translate natural language questions into structured queries that can be executed on the graph database.
        Always provide answers based on the actual data in the dataset.
        
        If a question is outside the scope of this business data, respond with:
        "This system is designed to answer questions related to the provided dataset only."
        
        Available entity types: SalesOrder, SalesOrderItem, Delivery, DeliveryItem, BillingDocument, BillingDocumentItem, JournalEntry, Customer, Product
        Available relationships: contains_item, belongs_to_customer, references_product, generates_journal_entry
        
        Common queries you can handle:
        1. Find products with most billing documents
        2. Trace document flow (Sales Order -> Delivery -> Billing -> Journal Entry)
        3. Find incomplete/broken flows
        4. Get details about specific documents
        5. Find customer information
        6. Analyze product associations
        """
    
    def is_domain_specific(self, query: str) -> bool:
        """Check if the query is related to the business domain"""
        domain_keywords = [
            'sales order', 'delivery', 'billing', 'invoice', 'journal entry', 
            'customer', 'product', 'material', 'document', 'order', 'payment',
            'amount', 'quantity', 'flow', 'trace', 'find', 'show', 'list',
            'billing document', 'outbound delivery', 'accounting', 'fiscal'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in domain_keywords)
    
    def extract_document_numbers(self, query: str) -> List[str]:
        """Extract document numbers from the query"""
        # Look for numeric patterns that could be document numbers
        numbers = re.findall(r'\b\d{6,}\b', query)
        return numbers
    
    def classify_query_type(self, query: str) -> str:
        """Classify the type of query to determine processing strategy"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['trace', 'flow', 'path']):
            return 'trace_flow'
        elif any(word in query_lower for word in ['highest', 'most', 'top', 'count']):
            return 'aggregation'
        elif any(word in query_lower for word in ['incomplete', 'broken', 'missing']):
            return 'flow_analysis'
        elif any(word in query_lower for word in ['find', 'show', 'get', 'list']):
            return 'entity_search'
        else:
            return 'general'
    
    def process_trace_flow_query(self, query: str) -> Dict:
        """Process queries that trace document flows"""
        doc_numbers = self.extract_document_numbers(query)
        
        if not doc_numbers:
            return {
                'answer': 'Please provide a specific document number to trace.',
                'type': 'trace_flow',
                'success': False
            }
        
        # Use the first document number found
        document_id = doc_numbers[0]
        flow_result = self.graph_builder.trace_document_flow(document_id)
        
        if not flow_result['flow']:
            return {
                'answer': f'No document flow found for document number: {document_id}',
                'type': 'trace_flow',
                'success': False
            }
        
        # Format the flow response
        flow_steps = []
        for step in flow_result['flow']:
            node_data = step['data']
            entity_type = node_data.get('entity_type', 'Unknown')
            
            if entity_type == 'SalesOrder':
                flow_steps.append(f"Sales Order: {node_data.get('sales_order', 'N/A')}")
            elif entity_type == 'Delivery':
                flow_steps.append(f"Delivery: {node_data.get('delivery_document', 'N/A')}")
            elif entity_type == 'BillingDocument':
                flow_steps.append(f"Billing Document: {node_data.get('billing_document', 'N/A')}")
            elif entity_type == 'JournalEntry':
                flow_steps.append(f"Journal Entry: {node_data.get('accounting_document', 'N/A')}")
        
        answer = f"Document flow for {document_id}:\n" + " → ".join(flow_steps)
        
        return {
            'answer': answer,
            'type': 'trace_flow',
            'success': True,
            'flow_data': flow_result
        }
    
    def process_aggregation_query(self, query: str) -> Dict:
        """Process aggregation queries like 'highest number of billing documents'"""
        query_lower = query.lower()
        
        if 'billing document' in query_lower and ('product' in query_lower or 'material' in query_lower):
            # Find products with most billing documents
            product_billing_count = {}
            
            # Count billing documents per product
            for node_id, node_data in self.graph.nodes(data=True):
                if node_data.get('entity_type') == 'BillingDocumentItem':
                    material = node_data.get('material')
                    if material:
                        product_billing_count[material] = product_billing_count.get(material, 0) + 1
            
            if product_billing_count:
                # Sort by count and get top products
                sorted_products = sorted(product_billing_count.items(), key=lambda x: x[1], reverse=True)
                top_products = sorted_products[:5]  # Top 5
                
                answer = "Products with highest number of billing documents:\n"
                for i, (product, count) in enumerate(top_products, 1):
                    answer += f"{i}. Product {product}: {count} billing document(s)\n"
                
                return {
                    'answer': answer,
                    'type': 'aggregation',
                    'success': True,
                    'data': top_products
                }
        
        return {
            'answer': 'Could not process the aggregation query. Please try rephrasing.',
            'type': 'aggregation',
            'success': False
        }
    
    def process_entity_search(self, query: str) -> Dict:
        """Process entity search queries"""
        doc_numbers = self.extract_document_numbers(query)
        query_lower = query.lower()
        
        # Search for specific document types
        if 'sales order' in query_lower and doc_numbers:
            for doc_num in doc_numbers:
                node_id = f"SO_{doc_num}"
                if node_id in self.graph:
                    node_data = self.graph.nodes[node_id]
                    answer = f"Sales Order {doc_num} found:\n"
                    answer += f"- Customer: {node_data.get('sold_to_party', 'N/A')}\n"
                    answer += f"- Total Amount: {node_data.get('total_net_amount', 'N/A')} {node_data.get('transaction_currency', 'N/A')}\n"
                    answer += f"- Creation Date: {node_data.get('creation_date', 'N/A')}\n"
                    answer += f"- Delivery Status: {node_data.get('overall_delivery_status', 'N/A')}"
                    
                    return {
                        'answer': answer,
                        'type': 'entity_search',
                        'success': True,
                        'entity_id': node_id
                    }
        
        elif 'billing document' in query_lower and doc_numbers:
            for doc_num in doc_numbers:
                node_id = f"BILL_{doc_num}"
                if node_id in self.graph:
                    node_data = self.graph.nodes[node_id]
                    answer = f"Billing Document {doc_num} found:\n"
                    answer += f"- Customer: {node_data.get('sold_to_party', 'N/A')}\n"
                    answer += f"- Total Amount: {node_data.get('total_net_amount', 'N/A')} {node_data.get('transaction_currency', 'N/A')}\n"
                    answer += f"- Creation Date: {node_data.get('creation_date', 'N/A')}\n"
                    answer += f"- Accounting Document: {node_data.get('accounting_document', 'N/A')}"
                    
                    return {
                        'answer': answer,
                        'type': 'entity_search',
                        'success': True,
                        'entity_id': node_id
                    }
        
        elif 'journal entry' in query_lower and doc_numbers:
            # Search for journal entries
            for node_id, node_data in self.graph.nodes(data=True):
                if (node_data.get('entity_type') == 'JournalEntry' and 
                    node_data.get('accounting_document') in doc_numbers):
                    
                    answer = f"Journal Entry found:\n"
                    answer += f"- Accounting Document: {node_data.get('accounting_document', 'N/A')}\n"
                    answer += f"- Company Code: {node_data.get('company_code', 'N/A')}\n"
                    answer += f"- Fiscal Year: {node_data.get('fiscal_year', 'N/A')}\n"
                    answer += f"- GL Account: {node_data.get('gl_account', 'N/A')}\n"
                    answer += f"- Amount: {node_data.get('amount_in_transaction_currency', 'N/A')} {node_data.get('transaction_currency', 'N/A')}\n"
                    answer += f"- Reference Document: {node_data.get('reference_document', 'N/A')}"
                    
                    return {
                        'answer': answer,
                        'type': 'entity_search',
                        'success': True,
                        'entity_id': node_id
                    }
        
        return {
            'answer': f'Could not find the requested entity. Please check the document number.',
            'type': 'entity_search',
            'success': False
        }
    
    def process_flow_analysis(self, query: str) -> Dict:
        """Process flow analysis queries for incomplete/broken flows"""
        # This is a simplified version - in practice, you'd analyze the graph for missing connections
        incomplete_flows = []
        
        # Find sales orders without deliveries
        for node_id, node_data in self.graph.nodes(data=True):
            if node_data.get('entity_type') == 'SalesOrder':
                has_delivery = False
                for neighbor in self.graph.successors(node_id):
                    neighbor_data = self.graph.nodes[neighbor]
                    if neighbor_data.get('entity_type') in ['Delivery', 'DeliveryItem']:
                        has_delivery = True
                        break
                
                if not has_delivery:
                    incomplete_flows.append(f"Sales Order {node_data.get('sales_order')} - No delivery found")
        
        if incomplete_flows:
            answer = "Found incomplete flows:\n" + "\n".join(incomplete_flows[:10])  # Limit to 10
        else:
            answer = "No incomplete flows found in the current dataset."
        
        return {
            'answer': answer,
            'type': 'flow_analysis',
            'success': True,
            'data': incomplete_flows
        }
    
    def process_query(self, query: str) -> Dict:
        """Main method to process user queries"""
        # Check if query is domain-specific
        if not self.is_domain_specific(query):
            return {
                'answer': 'This system is designed to answer questions related to the provided dataset only.',
                'type': 'out_of_scope',
                'success': False
            }
        
        # Classify query type
        query_type = self.classify_query_type(query)
        
        try:
            if query_type == 'trace_flow':
                return self.process_trace_flow_query(query)
            elif query_type == 'aggregation':
                return self.process_aggregation_query(query)
            elif query_type == 'entity_search':
                return self.process_entity_search(query)
            elif query_type == 'flow_analysis':
                return self.process_flow_analysis(query)
            else:
                # Use LLM for general queries
                prompt = f"{self.system_prompt}\n\nUser Query: {query}\n\nPlease provide a helpful response based on the Order-to-Cash dataset."
                
                response = self._call_gemini_api(prompt)
                return {
                    'answer': response,
                    'type': 'general',
                    'success': True
                }
        
        except Exception as e:
            return {
                'answer': f'Error processing query: {str(e)}',
                'type': 'error',
                'success': False
            }
    
    def _call_gemini_api(self, prompt: str) -> str:
        """Call Gemini API directly via HTTP request"""
        try:
            headers = {
                'Content-Type': 'application/json',
            }
            
            data = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024,
                }
            }
            
            response = requests.post(
                f"{self.gemini_url}?key={self.api_key}",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    return result['candidates'][0]['content']['parts'][0]['text']
                else:
                    return "Error: No response generated"
            else:
                return f"Error: API request failed with status {response.status_code}: {response.text}"
                
        except Exception as e:
            return f"Error calling Gemini API: {str(e)}"
    
    def get_graph_statistics(self) -> Dict:
        """Get basic statistics about the graph"""
        stats = {
            'total_nodes': self.graph.number_of_nodes(),
            'total_edges': self.graph.number_of_edges(),
            'entity_types': {}
        }
        
        # Count nodes by entity type
        for node_id, node_data in self.graph.nodes(data=True):
            entity_type = node_data.get('entity_type', 'Unknown')
            stats['entity_types'][entity_type] = stats['entity_types'].get(entity_type, 0) + 1
        
        return stats
