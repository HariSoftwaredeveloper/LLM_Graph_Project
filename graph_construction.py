
import json
import os
import networkx as nx
import pandas as pd
from typing import Dict, List, Any
import glob

class GraphBuilder:
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.graph = nx.DiGraph()
        self.node_types = {}
        self.edge_types = {}
        
    def load_jsonl_data(self, file_path: str) -> List[Dict]:
        """Load data from JSONL files"""
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data.append(json.loads(line))
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
        return data
    
    def create_sales_order_nodes(self):
        """Create nodes for sales orders and items"""
        # Sales Order Headers
        so_headers_files = glob.glob(os.path.join(self.data_path, "sales_order_headers", "*.jsonl"))
        for file_path in so_headers_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"SO_{record['salesOrder']}"
                self.graph.add_node(node_id, 
                    entity_type="SalesOrder",
                    sales_order=record['salesOrder'],
                    sales_order_type=record['salesOrderType'],
                    sold_to_party=record['soldToParty'],
                    creation_date=record['creationDate'],
                    total_net_amount=record['totalNetAmount'],
                    transaction_currency=record['transactionCurrency'],
                    overall_delivery_status=record['overallDeliveryStatus']
                )
                self.node_types[node_id] = "SalesOrder"
        
        # Sales Order Items
        so_items_files = glob.glob(os.path.join(self.data_path, "sales_order_items", "*.jsonl"))
        for file_path in so_items_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"SOI_{record['salesOrder']}_{record['salesOrderItem']}"
                self.graph.add_node(node_id,
                    entity_type="SalesOrderItem",
                    sales_order=record['salesOrder'],
                    sales_order_item=record['salesOrderItem'],
                    material=record['material'],
                    requested_quantity=record['requestedQuantity'],
                    net_amount=record['netAmount']
                )
                self.node_types[node_id] = "SalesOrderItem"
                
                # Connect to header
                header_id = f"SO_{record['salesOrder']}"
                if header_id in self.graph:
                    self.graph.add_edge(header_id, node_id, relationship="contains_item")
                    self.edge_types[(header_id, node_id)] = "contains_item"
    
    def create_delivery_nodes(self):
        """Create nodes for deliveries and items"""
        # Delivery Headers
        delivery_headers_files = glob.glob(os.path.join(self.data_path, "outbound_delivery_headers", "*.jsonl"))
        for file_path in delivery_headers_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"DEL_{record['deliveryDocument']}"
                self.graph.add_node(node_id,
                    entity_type="Delivery",
                    delivery_document=record['deliveryDocument'],
                    creation_date=record['creationDate'],
                    shipping_point=record.get('shippingPoint', ''),
                    overall_goods_movement_status=record.get('overallGoodsMovementStatus', '')
                )
                self.node_types[node_id] = "Delivery"
        
        # Delivery Items
        delivery_items_files = glob.glob(os.path.join(self.data_path, "outbound_delivery_items", "*.jsonl"))
        for file_path in delivery_items_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"DELI_{record['deliveryDocument']}_{record['deliveryDocumentItem']}"
                self.graph.add_node(node_id,
                    entity_type="DeliveryItem",
                    delivery_document=record['deliveryDocument'],
                    delivery_document_item=record['deliveryDocumentItem'],
                    material=record.get('material', ''),
                    actual_delivered_quantity=record['actualDeliveryQuantity']
                )
                self.node_types[node_id] = "DeliveryItem"
                
                # Connect to header
                header_id = f"DEL_{record['deliveryDocument']}"
                if header_id in self.graph:
                    self.graph.add_edge(header_id, node_id, relationship="contains_item")
                    self.edge_types[(header_id, node_id)] = "contains_item"
    
    def create_billing_nodes(self):
        """Create nodes for billing documents and items"""
        # Billing Headers
        billing_headers_files = glob.glob(os.path.join(self.data_path, "billing_document_headers", "*.jsonl"))
        for file_path in billing_headers_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"BILL_{record['billingDocument']}"
                self.graph.add_node(node_id,
                    entity_type="BillingDocument",
                    billing_document=record['billingDocument'],
                    billing_document_type=record['billingDocumentType'],
                    sold_to_party=record['soldToParty'],
                    creation_date=record['creationDate'],
                    total_net_amount=record['totalNetAmount'],
                    transaction_currency=record['transactionCurrency'],
                    company_code=record['companyCode'],
                    fiscal_year=record['fiscalYear'],
                    accounting_document=record['accountingDocument']
                )
                self.node_types[node_id] = "BillingDocument"
        
        # Billing Items
        billing_items_files = glob.glob(os.path.join(self.data_path, "billing_document_items", "*.jsonl"))
        for file_path in billing_items_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"BILLI_{record['billingDocument']}_{record['billingDocumentItem']}"
                self.graph.add_node(node_id,
                    entity_type="BillingDocumentItem",
                    billing_document=record['billingDocument'],
                    billing_document_item=record['billingDocumentItem'],
                    material=record['material'],
                    billing_quantity=record['billingQuantity'],
                    net_amount=record['netAmount']
                )
                self.node_types[node_id] = "BillingDocumentItem"
                
                # Connect to header
                header_id = f"BILL_{record['billingDocument']}"
                if header_id in self.graph:
                    self.graph.add_edge(header_id, node_id, relationship="contains_item")
                    self.edge_types[(header_id, node_id)] = "contains_item"
    
    def create_journal_entry_nodes(self):
        """Create nodes for journal entries"""
        journal_files = glob.glob(os.path.join(self.data_path, "journal_entry_items_accounts_receivable", "*.jsonl"))
        for file_path in journal_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"JE_{record['companyCode']}_{record['fiscalYear']}_{record['accountingDocument']}_{record['accountingDocumentItem']}"
                self.graph.add_node(node_id,
                    entity_type="JournalEntry",
                    company_code=record['companyCode'],
                    fiscal_year=record['fiscalYear'],
                    accounting_document=record['accountingDocument'],
                    accounting_document_item=record['accountingDocumentItem'],
                    gl_account=record['glAccount'],
                    reference_document=record.get('referenceDocument', ''),
                    transaction_currency=record['transactionCurrency'],
                    amount_in_transaction_currency=record['amountInTransactionCurrency'],
                    posting_date=record['postingDate'],
                    document_date=record['documentDate']
                )
                self.node_types[node_id] = "JournalEntry"
    
    def create_customer_nodes(self):
        """Create nodes for customers/business partners"""
        customer_files = glob.glob(os.path.join(self.data_path, "business_partners", "*.jsonl"))
        for file_path in customer_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"CUST_{record['businessPartner']}"
                self.graph.add_node(node_id,
                    entity_type="Customer",
                    business_partner=record['businessPartner'],
                    business_partner_type=record.get('businessPartnerType', ''),
                    creation_date=record.get('creationDate', '')
                )
                self.node_types[node_id] = "Customer"
    
    def create_product_nodes(self):
        """Create nodes for products/materials"""
        product_files = glob.glob(os.path.join(self.data_path, "products", "*.jsonl"))
        for file_path in product_files:
            data = self.load_jsonl_data(file_path)
            for record in data:
                node_id = f"PROD_{record['product']}"
                self.graph.add_node(node_id,
                    entity_type="Product",
                    product=record['product'],
                    product_type=record.get('productType', ''),
                    creation_date=record.get('creationDate', '')
                )
                self.node_types[node_id] = "Product"
    
    def create_relationships(self):
        """Create relationships between different entities"""
        # This is a simplified version - in practice, you'd need to match based on business keys
        
        # For each node, try to find related nodes
        for node_id, node_data in self.graph.nodes(data=True):
            entity_type = node_data.get('entity_type')
            
            if entity_type == "SalesOrder":
                # Connect to customer
                sold_to_party = node_data.get('sold_to_party')
                if sold_to_party:
                    customer_id = f"CUST_{sold_to_party}"
                    if customer_id in self.graph:
                        self.graph.add_edge(node_id, customer_id, relationship="belongs_to_customer")
                        self.edge_types[(node_id, customer_id)] = "belongs_to_customer"
            
            elif entity_type == "SalesOrderItem":
                # Connect to product
                material = node_data.get('material')
                if material:
                    product_id = f"PROD_{material}"
                    if product_id in self.graph:
                        self.graph.add_edge(node_id, product_id, relationship="references_product")
                        self.edge_types[(node_id, product_id)] = "references_product"
            
            elif entity_type == "BillingDocument":
                # Connect to journal entry
                accounting_doc = node_data.get('accounting_document')
                company_code = node_data.get('company_code')
                fiscal_year = node_data.get('fiscal_year')
                if accounting_doc and company_code and fiscal_year:
                    # Look for corresponding journal entry
                    for je_node_id, je_data in self.graph.nodes(data=True):
                        if (je_data.get('entity_type') == 'JournalEntry' and 
                            je_data.get('accounting_document') == accounting_doc and
                            je_data.get('company_code') == company_code and
                            je_data.get('fiscal_year') == fiscal_year):
                            self.graph.add_edge(node_id, je_node_id, relationship="generates_journal_entry")
                            self.edge_types[(node_id, je_node_id)] = "generates_journal_entry"
                            break
    
    def build_graph(self):
        """Build the complete graph"""
        print("Creating sales order nodes...")
        self.create_sales_order_nodes()
        
        print("Creating delivery nodes...")
        self.create_delivery_nodes()
        
        print("Creating billing nodes...")
        self.create_billing_nodes()
        
        print("Creating journal entry nodes...")
        self.create_journal_entry_nodes()
        
        print("Creating customer nodes...")
        self.create_customer_nodes()
        
        print("Creating product nodes...")
        self.create_product_nodes()
        
        print("Creating relationships...")
        self.create_relationships()
        
        print(f"Graph built successfully! Nodes: {self.graph.number_of_nodes()}, Edges: {self.graph.number_of_edges()}")
        return self.graph
    
    def get_node_info(self, node_id: str) -> Dict:
        """Get information about a specific node"""
        if node_id in self.graph:
            node_data = self.graph.nodes[node_id]
            connections = list(self.graph.neighbors(node_id))
            return {
                'node_data': node_data,
                'connections': connections,
                'connection_count': len(connections)
            }
        return {}
    
    def find_nodes_by_type(self, entity_type: str) -> List[str]:
        """Find all nodes of a specific type"""
        return [node_id for node_id, data in self.graph.nodes(data=True) 
                if data.get('entity_type') == entity_type]
    
    def trace_document_flow(self, document_id: str) -> Dict:
        """Trace the flow from sales order to journal entry"""
        flow = []
        
        # Find the starting node (could be any document type)
        start_node = None
        for node_id, data in self.graph.nodes(data=True):
            if (document_id in data.get('sales_order', '') or 
                document_id in data.get('delivery_document', '') or
                document_id in data.get('billing_document', '') or
                document_id in data.get('accounting_document', '')):
                start_node = node_id
                break
        
        if start_node:
            flow.append({'node': start_node, 'data': self.graph.nodes[start_node]})
            
            # Trace forward and backward
            visited = set([start_node])
            
            # Forward traversal
            queue = [start_node]
            while queue:
                current = queue.pop(0)
                for neighbor in self.graph.successors(current):
                    if neighbor not in visited:
                        flow.append({'node': neighbor, 'data': self.graph.nodes[neighbor]})
                        visited.add(neighbor)
                        queue.append(neighbor)
            
            # Backward traversal
            queue = [start_node]
            while queue:
                current = queue.pop(0)
                for neighbor in self.graph.predecessors(current):
                    if neighbor not in visited:
                        flow.append({'node': neighbor, 'data': self.graph.nodes[neighbor]})
                        visited.add(neighbor)
                        queue.append(neighbor)
        
        return {'flow': flow, 'start_document': document_id}
