# Flux Text-to-Image Service

This project provides a web interface to generate images from text prompts using the Stable Diffusion XL model, served by a FastAPI backend.

## Project Structure

- `frontend/`: Contains the user-facing HTML/CSS/JS application.
- `backend/`: Contains the FastAPI microservice and image generation logic.
  - `generate_image.py`: A class that handles loading the model and running inference.
  - `main.py`: The FastAPI application that serves the model and generated images.
  - `requirements.txt`: Python dependencies for the backend.
  - `generated_images/`: Directory where output images are saved (created automatically).

## Setup

1.  **Clone the repository (if you haven't already):**
    ```bash
    git clone <repository-url>
    cd flux_text_to_image
    ```

2.  **Set up the Python environment:**
    It is highly recommended to use a virtual environment. The following commands assume you are using `conda`.

    ```bash
    # Create and activate a new conda environment
    conda create --name flux_env python=3.9
    conda activate flux_env
    ```

3.  **Install backend dependencies:**
    Navigate to the backend directory and install the required packages.

    ```bash
    cd backend
    pip install -r requirements.txt
    ```
    *Note: The installation, especially for PyTorch, can take a significant amount of time.*

## Running the Application

You need to run the backend server first.

1.  **Start the Backend Service:**
    From the `backend` directory, run the Uvicorn server:

    ```bash
    cd backend
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```
    - The server will start on `http://0.0.0.0:8000`.
    - The first time you start it, it will download the Stable Diffusion model (several gigabytes) and compile it. This process is lengthy and may take over 15-20 minutes depending on your network and hardware. Subsequent startups will be much faster.

2.  **Access the Frontend:**
    Once the backend server is running and you see the "Model ready" message, open the `frontend/index.html` file in your web browser.

    - You can do this by navigating to the file in your file explorer and double-clicking it.
    - Alternatively, you can serve it with a simple python webserver from the project root directory: `python3 -m http.server 8080` and then navigate to `http://localhost:8080/frontend/`.

3.  **Generate an Image:**
    - Use the web interface to enter a prompt.
    - Click "Generate".
    - The image will appear below the form once generation is complete.

## How It Works

- The **FastAPI backend** (`backend/main.py`) loads the `ImageGenerator` class on startup. This loads the entire Stable Diffusion model into GPU memory and compiles it for performance.
- The **frontend** (`frontend/index.html`) sends a POST request to the `/generate` endpoint of the backend API.
- The backend generates the image and saves it to the `backend/generated_images` directory.
- The backend responds with a JSON object containing the URL of the generated image.
- The frontend then displays this image. 