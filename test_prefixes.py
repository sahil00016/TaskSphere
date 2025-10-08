import json
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings

client = TestClient(app)

# Test route without API prefix (direct path)
auth_register_response = client.post("/auth/register", json={
    "email": "direct_path@example.com",
    "password": "password123",
    "name": "Direct Path User"
})
print(f"Direct path status code: {auth_register_response.status_code}")
if auth_register_response.status_code != 404:
    print(f"Direct path response: {auth_register_response.text}")

# Test with API_V1_STR prefix
api_v1_response = client.post(f"{settings.API_V1_STR}/auth/register", json={
    "email": "prefix_path@example.com", 
    "password": "password123",
    "name": "Prefix Path User"
})
print(f"API_V1_STR prefix status code: {api_v1_response.status_code}")
if api_v1_response.status_code != 404:
    print(f"API_V1_STR prefix response: {api_v1_response.text}")

# Print API_V1_STR value for reference
print(f"API_V1_STR value: '{settings.API_V1_STR}'")

# Print all routes
print("\nAll routes:")
for route in app.routes:
    print(f"- {route.path} {route.methods}")