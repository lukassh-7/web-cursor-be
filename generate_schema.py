#!/usr/bin/env python3
"""
Script to generate OpenAPI schema from Django Ninja API
Run this whenever you update your API to regenerate the schema
"""
import os
import sys
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'caretai_backend.settings')
django.setup()

from caretai_backend.urls import api

def generate_openapi_schema():
    """Generate and save OpenAPI schema to file"""
    schema = api.get_openapi_schema()
    
    # Pretty print the JSON
    schema_json = json.dumps(schema, indent=2)
    
    # Write to file
    with open('openapi_schema.json', 'w') as f:
        f.write(schema_json)
    
    print("✅ OpenAPI schema generated successfully!")
    print("📁 Saved to: openapi_schema.json")
    print("🔄 Run 'npm run generate-types' to generate TypeScript types")

if __name__ == "__main__":
    generate_openapi_schema()
