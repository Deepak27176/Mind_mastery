import requests
import json

# URL and data
url = 'http://localhost:11434/api/generate'
headers = {'Content-Type': 'application/json'}
data = {
    'model': 'qwen',
    'input': "Rinky's donkey's name is Ragu. She takes care of all the donkeys at the zoo.",
    'config': '/home/harry/Desktop/ventures/mind_mastery/fastapi-backend/app/models/flashcard.json'
}

# Sending POST request
response = requests.post(url, headers=headers, data=json.dumps(data))

# Checking the response
if response.status_code == 200:
    print('Response:', response.json())  # Assuming the response is JSON
else:
    print(f'Failed to get response, status code: {response.status_code}')




