# Flux Text-to-Image Service

This project provides a web interface to generate images from text prompts using the Stable Diffusion XL model, served by a FastAPI backend.

## Quick Start (for VS Code Remote Users)

This is the easiest way to get up and running.

1.  **Open the project in VS Code.** If you're not already there, open the `flux_text_to_image` folder.

2.  **Open a New Terminal.** You can do this from the menu (`Terminal > New Terminal`) or by pressing `` ` ``.

3.  **Install Dependencies.** Run the following command in the terminal. This will install all the necessary Python packages. This step can take a long time, especially the first time.
    ```bash
    pip install -r backend/requirements.txt
    ```

4.  **Start the Backend Server.** Run this command **from the project's root directory** (`flux_text_to_image/`) to start the image generation server.
    ```bash
    python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --root-path /
    ```
    - **Wait for the model to load.** The first time you run this, it will download several gigabytes of model files and then compile them. This can take **over 20 minutes**. You will see a lot of download progress bars. The server is ready when you see the message: `Uvicorn running on http://0.0.0.0:8000`.

5.  **Forward the Port.**
    - A popup should appear in VS Code asking if you want to "Forward port 8000". Click **"Forward Port"**.
    - If it doesn't appear, open the **Ports** tab in the terminal pane, and click **"Forward a Port"**, then enter `8000`.

6.  **Open the App.**
    - Once the port is forwarded, VS Code will show you a "Local Address". It should be `http://localhost:8000`.
    - **Click on that link** or open it in your local web browser.

You should now see the web interface and be able to generate images!

---

## Manual Setup

Follow these steps if you are not using the VS Code remote development environment.

1.  **Clone the repository (if you haven't already):**
    ```bash
    git clone <repository-url>
    cd flux_text_to_image
    ```

2.  **Set up a Python Environment:**
    It is highly recommended to use a virtual environment.
    ```bash
    # Create and activate a new virtual environment
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install backend dependencies:**
    ```bash
    pip install -r backend/requirements.txt
    ```

4.  **Start the Backend Service:**
    ```bash
    # From the project's root directory
    python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --root-path /
    ```

5.  **Access the Application:**
    - If you are running on a remote server, you will need to use SSH to forward port 8000.
      ```bash
      ssh -L 8000:localhost:8000 user@your_server_ip
      ```
    - Then, open `http://localhost:8000` in your local web browser. 