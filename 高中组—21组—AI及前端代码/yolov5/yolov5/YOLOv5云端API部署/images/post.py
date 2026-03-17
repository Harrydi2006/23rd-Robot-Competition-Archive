import requests
import json

url = 'http://127.0.0.1:8090/detect'
files = {'file': open('./2023-07-07-18-44-31.jpg', 'rb')}
r = requests.post(url, files=files)
print(r.text)