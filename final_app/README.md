# LittleBooky - AI Powered Storybook Generator

LittleBooky is a Flask-based web application that generates personalized children's storybooks using AI.  
The user can enter details like child name, parent/guardian name, relationship, theme, dedication, and page count, and the system creates a structured storybook with page-wise story content and illustrations.

## Features

- User registration and login
- Personalized AI story generation
- Page-wise story structure
- AI-based image generation
- Local fallback illustration support
- Premium dashboard for viewing generated books
- Clean story reader layout with previous/next navigation
- Dynamic pricing based on page count
- Checkout/demo order workflow
- SQLite database storage

## Tech Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Gemini API
- NVIDIA Image API
- Pillow

## Project Structure

```bash
littlebooky/
│── app.py
│── gemini_helper.py
│── nvidia_image_helper.py
│── ai_illustration.py
│── requirements.txt
│── .env.example
│── README.md
│── templates/
│── static/
