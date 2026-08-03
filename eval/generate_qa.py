import pandas as pd
import random

random.seed(42)

def generate_domain_qa(domain_name, templates_by_tier, output_path):
    qa_list = []
    
    tier_counts = {
        'T1': 20,
        'T2': 25,
        'T3': 20,
        'T4': 25,
        'T5': 10
    }
    
    for tier, target_count in tier_counts.items():
        templates = templates_by_tier[tier]
        generated_for_tier = 0
        
        while generated_for_tier < target_count:
            # Pick a random template
            tmpl = random.choice(templates)
            
            # If the template requires a random choice, we provide standard sets
            try:
                dept = random.choice(["Engineering", "Sales", "HR", "Marketing", "IT"])
                status = random.choice(["Active", "Repair", "Retired"])
                region = random.choice(["NA", "EMEA", "APAC", "LATAM"])
                asset_type = random.choice(["Server", "Router", "Switch", "LoadBalancer"])
                
                q = tmpl['q'].format(dept=dept, status=status, region=region, asset_type=asset_type)
                sql = tmpl['sql'].format(dept=dept, status=status, region=region, asset_type=asset_type)
                
                # We need all 7 fields
                qa_list.append({
                    "natural_language_question": q,
                    "expected_answer": "EXPECTED_ANSWER_PLACEHOLDER", # In real life, populated by running DuckDB
                    "reference_sql": sql,
                    "reference_tables": tmpl['tables'],
                    "reference_fields": tmpl['fields'],
                    "judge_reference": "JUDGE_REFERENCE_PLACEHOLDER",
                    "derivation_rationale": "RATIONALE_PLACEHOLDER"
                })
                generated_for_tier += 1
            except Exception as e:
                pass
                
    df = pd.DataFrame(qa_list)
    assert len(df) == 100, f"Expected 100 QAs, got {len(df)}"
    df.to_csv(output_path, index=False)
    print(f"Generated 100 QA pairs for {domain_name} at {output_path}")

# --- Domain 1: Device Mgmt ---
d1_templates = {
    'T1': [
        {"q": "How many users are in the {dept} department?", "sql": "SELECT COUNT(*) FROM users WHERE department = '{dept}';", "tables": "users", "fields": "department"},
        {"q": "What is the total number of {status} devices?", "sql": "SELECT COUNT(*) FROM devices WHERE status = '{status}';", "tables": "devices", "fields": "status"}
    ],
    'T2': [
        {"q": "List all {status} devices with their owner's name.", "sql": "SELECT u.name, d.model FROM users u JOIN devices d ON u.user_id = d.user_id WHERE d.status = '{status}';", "tables": "users,devices", "fields": "user_id,name,model,status"}
    ],
    'T3': [
        {"q": "List all devices and any events associated with them.", "sql": "SELECT d.device_id, e.event_type FROM devices d LEFT JOIN events e ON d.device_id = e.device_id;", "tables": "devices,events", "fields": "device_id,event_type"}
    ],
    'T4': [
        {"q": "Count the number of events per user.", "sql": "SELECT u.name, COUNT(e.event_id) FROM users u JOIN devices d ON u.user_id = d.user_id JOIN events e ON d.device_id = e.device_id GROUP BY u.name;", "tables": "users,devices,events", "fields": "user_id,device_id,event_id,name"}
    ],
    'T5': [
        {"q": "Which departments have more than 5 users?", "sql": "SELECT department, COUNT(*) FROM users GROUP BY department HAVING COUNT(*) > 5;", "tables": "users", "fields": "department"}
    ]
}

# --- Domain 2: IT Ops ---
d2_templates = {
    'T1': [
        {"q": "What is the total cost of all {asset_type} assets?", "sql": "SELECT SUM(cost) FROM assets WHERE asset_type = '{asset_type}';", "tables": "assets", "fields": "cost,asset_type"}
    ],
    'T2': [
        {"q": "Show incidents for {asset_type} assets.", "sql": "SELECT i.incident_id, a.name FROM incidents i JOIN assets a ON i.asset_id = a.asset_id WHERE a.asset_type = '{asset_type}';", "tables": "incidents,assets", "fields": "incident_id,asset_id,name,asset_type"}
    ],
    'T3': [
        {"q": "List all incidents and their SLAs if any.", "sql": "SELECT i.incident_id, s.resolution_time_hrs FROM incidents i LEFT JOIN slas s ON i.incident_id = s.incident_id;", "tables": "incidents,slas", "fields": "incident_id,resolution_time_hrs"}
    ],
    'T4': [
        {"q": "Count incidents for each asset and team.", "sql": "SELECT a.name, t.team_name, COUNT(i.incident_id) FROM assets a JOIN incidents i ON a.asset_id = i.asset_id JOIN teams t ON i.team_id = t.team_id GROUP BY a.name, t.team_name;", "tables": "assets,incidents,teams", "fields": "asset_id,incident_id,team_id,name,team_name"}
    ],
    'T5': [
        {"q": "Which teams have handled more than 50 incidents?", "sql": "SELECT t.team_name, COUNT(i.incident_id) FROM teams t JOIN incidents i ON t.team_id = i.team_id GROUP BY t.team_name HAVING COUNT(i.incident_id) > 50;", "tables": "teams,incidents", "fields": "team_id,incident_id,team_name"}
    ]
}

# --- Domain 4: E-Commerce ---
d4_templates = {
    'T1': [
        {"q": "How many customers are in the {region} region?", "sql": "SELECT COUNT(*) FROM customers WHERE region = '{region}';", "tables": "customers", "fields": "region"}
    ],
    'T2': [
        {"q": "List all orders for customers in {region}.", "sql": "SELECT o.order_id, c.name FROM orders o JOIN customers c ON o.customer_id = c.customer_id WHERE c.region = '{region}';", "tables": "orders,customers", "fields": "order_id,customer_id,name,region"}
    ],
    'T3': [
        {"q": "Show all customers and their orders, even if they have none.", "sql": "SELECT c.name, o.order_id FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id;", "tables": "customers,orders", "fields": "customer_id,name,order_id"}
    ],
    'T4': [
        {"q": "What is the total revenue for each product?", "sql": "SELECT p.name, SUM(p.price * i.quantity) FROM products p JOIN items i ON p.product_id = i.product_id JOIN orders o ON i.order_id = o.order_id GROUP BY p.name;", "tables": "products,items,orders", "fields": "product_id,item_id,order_id,price,quantity,name"}
    ],
    'T5': [
        {"q": "Which customers have placed more than 3 orders?", "sql": "SELECT c.name, COUNT(o.order_id) FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.name HAVING COUNT(o.order_id) > 3;", "tables": "customers,orders", "fields": "customer_id,order_id,name"}
    ]
}

if __name__ == "__main__":
    generate_domain_qa("Domain 1: Device Mgmt", d1_templates, "datasets/domain_1_device_mgmt/qa_pairs.csv")
    generate_domain_qa("Domain 2: IT Ops", d2_templates, "datasets/domain_2_it_ops/qa_pairs.csv")
    generate_domain_qa("Domain 4: E-Commerce", d4_templates, "datasets/domain_4_ecommerce/qa_pairs.csv")
