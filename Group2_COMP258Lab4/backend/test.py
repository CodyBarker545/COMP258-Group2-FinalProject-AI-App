import requests

url = "http://127.0.0.1:5000/ask"
data = {
    "question": "Is the traffic heavy in Toronto today? Answer in one word."
}

response = requests.post(url, json=data)

if response.ok:
    print(response.json())
else:
    print("Error:", response.status_code, response.text)
