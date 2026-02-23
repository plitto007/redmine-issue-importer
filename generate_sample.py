import pandas as pd
import random

def generate_sample():
    data = []
    statuses = [1, 2, 3] # e.g. New, In Progress, Resolved
    priorities = [1, 2, 3] # Low, Normal, High
    
    for i in range(1, 11):
        data.append({
            'project_id': 1, # Replace with a valid test project ID
            'tracker_id': 1, # e.g. Bug or Feature
            'subject': f"Sample Auto-generated Issue {i}",
            'description': f"This is an automatically generated issue for testing the CSV importer. Test case #{i}",
            'status_id': random.choice(statuses),
            'priority_id': random.choice(priorities)
        })
        
    df = pd.DataFrame(data)
    df.to_csv('sample_issues.csv', index=False)
    print("Created sample_issues.csv successfully.")

if __name__ == '__main__':
    generate_sample()
