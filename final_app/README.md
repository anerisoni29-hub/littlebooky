# LittleBooky Premium

## Run locally

1. Open a terminal in `final_app`.
2. Create and activate a virtual environment.
3. Install dependencies.
4. Copy `.env.example` to `.env` and add your API keys.
5. Run the Flask app.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Then open `http://127.0.0.1:5000`.

## API setup

- Gemini is used for the story.
- NVIDIA is used for scene images when `NVIDIA_API_KEY` is present.
- If NVIDIA image generation fails, the app falls back to the built-in local illustration mode so the project still runs.

## Notes

- Create a new book after changing the code so you can see the new story and image pipeline.
- The default NVIDIA endpoint in `.env.example` is configurable with `NVIDIA_API_URL` in case your NVIDIA account uses a different image endpoint.
