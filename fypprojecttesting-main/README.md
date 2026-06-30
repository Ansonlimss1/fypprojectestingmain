# MyCar Advisor Malaysia

This project is a Streamlit-based car advisory chatbot for Malaysian car owners. It is suitable for an FYP demo and includes:

- Greetings function
- Car information function
- Why-this-car explanation
- Car comparison
- Driving usage recommendations
- Seat-based recommendations
- Maintenance advice

## Run locally

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the Streamlit app:

```bash
streamlit run projecttesting.py
```

3. Streamlit will open a local URL such as `http://localhost:8501`.

## Use Ollama locally

The chatbot includes optional Ollama AI responses. To use them:

1. Install and start Ollama on your computer.
2. Pull a model, for example:

```bash
ollama pull llama3.1
```

3. Run the Streamlit app and enable **Use Ollama responses** in the sidebar.

If Ollama is not running, the app will automatically use the built-in rule-based chatbot response instead.

## Make it public

1. Push this folder to a GitHub repository.
2. Go to Streamlit Community Cloud.
3. Create a new app and connect your GitHub repository.
4. Set the main file path to `projecttesting.py`.
5. Deploy the app.
6. Streamlit will provide a public link that you can share with other users.

## Example prompts

- Hello
- Tell me about Perodua Myvi 1.5 AV
- Why should I choose Perodua Alza 1.5 AV?
- Compare Perodua Myvi 1.5 AV vs Proton Saga 1.3 Premium S
- Recommend a car for family use
- Suggest a 7-seater car
- Maintenance advice for Honda City 1.5 RS e:HEV
