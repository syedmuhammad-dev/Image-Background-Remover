# ⚡ AI-Powered Background Remover Web App

## Project Overview

This is a clean, modern web application built using **Flask** and the **rembg** library, providing fast, AI-driven background removal from images. It handles file uploads, image processing, and secure file downloads entirely within the application framework.

This project demonstrates proficiency in:
* Full-Stack Python development (Flask).
* Handling asynchronous tasks (image processing) within a web context.
* Client-side interactions using JavaScript (AJAX/XHR) for progress tracking.
* Managing static and dynamic file serving.

## ✨ Features

* **AI-Powered Removal:** Uses the highly accurate `rembg` library (based on U^2-Net model).
* **Progress Tracking:** Real-time progress bar feedback during upload and processing.
* **Secure File Handling:** Utilizes `uuid` for unique, non-guessable filenames.
* **Cross-Browser Compatibility:** Simple, responsive design using Tailwind CSS.
* **Robust Error Handling:** Specific error messages for invalid files, timeouts, and processing failures.

## ⚙️ Installation and Setup

### Prerequisites

* Python 3.8+
* pip

### Steps

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/syedmuhammad-dev/Image-Background-Remover.git](https://github.com/syedmuhammad-dev/Image-Background-Remover.git)
    cd YourRepoName
    ```

2.  **Create a Virtual Environment (Recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use: venv\Scripts\activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

    *(Note: The first time you run the application, the `rembg` library will automatically download the necessary AI model weights (approx. 200MB).)*

## ▶️ How to Run

1.  Ensure you are in the project root directory and your virtual environment is active.
2.  Run the Flask application:
    ```bash
    python app.py
    ```

3.  Open your browser and navigate to:
    ```
    [http://127.0.0.1:5000](http://127.0.0.1:5000)
    ```

