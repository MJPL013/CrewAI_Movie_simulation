import requests
import time

BASE_URL = "http://127.0.0.1:8000"

# Create job with LOCAL LLM
response = requests.post(f"{BASE_URL}/api/previs/create", json={
    "creative_prompt": "Two people talking in a cafe",
    "max_iterations": 2,
    "llm_provider": "local_llm" 
})
job_id = response.json()["job_id"]
print(f"Job created: {job_id}")

# Poll status
while True:
    status = requests.get(f"{BASE_URL}/api/previs/status/{job_id}").json()
    print(f"Status: {status['status']}, Iteration: {status['current_iteration']}")
    
    if status['status'] in ['completed', 'failed']:
        if status['status'] == 'failed':
            print(f"Error: {status.get('error')}")
        break
    time.sleep(5)

# Get result
if status['status'] == 'completed':
    result = requests.get(f"{BASE_URL}/api/previs/result/{job_id}").json()
    print(f"Shots: {len(result['storyboard'])}")
    print(f"Output: {result['output_directory']}")