## To test backend

First navigate to the backend folder in the terminal and run:
pip install -r .\requirements.txt

Should install Flask and the other necessary libraries

Next, create a .env file in backend folder and store the variable:
GEMINI_API_KEY = "YOUR_API_KEY_HERE"

You can get a Gemini API key here:
https://aistudio.google.com/app/api-keys

Then:

- Open terminal and navigate to \backend
- enter command: python app.py
- Open another terminal and navigate to \backend again
- enter command: python .\test.py to run test script

## Should output "Yes" and path to sample_doc.txt
