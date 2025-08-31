# 🚀 MTR-me: Your Personal Network Oracle 🚀

Ever wondered what arcane magic is happening on the network path between a server and you? `MTR-me` is a tiny, hyper-focused web app that flips the script: it fires up an `mtr` trace *from the server back to you*, the visitor. It's a simple, elegant way to get a quick snapshot of the network path from a server's perspective, right from your browser.

This project was born from a real-world need for a quick, internal diagnostic tool. It's a little experiment in human-AI collaboration, designed to be a fire-and-forget utility, not a public-facing service.

## ✨ A Glimpse into the AI Forge ✨

This project is a testament to the power of modern AI collaboration, circa 2025. Here's the breakdown of its genesis:

*   **The Spark of an Idea:** The initial high-level prompt and project requirements were generated using **ChatGPT** powered by the **GPT-5** model.
*   **The Heavy Lifting:** The entire codebase, from the Python backend to the JavaScript frontend, including tests and this very README, was generated through a conversation with **Google's Gemini 2.5 models (Pro and Flash)**.

`MTR-me` is a pure-play example of prompt-driven development, showcasing how quickly a functional, specific tool can be built by leveraging advanced AI models.

## ⚡ Quickstart: Go Live in 60 Seconds ⚡

Getting `MTR-me` running is a breeze.

1.  **Clone & Setup:**
    ```bash
    git clone https://github.com/your-username/mtr-me.git
    cd mtr-me
    python3 -m venv .venv
    source .venv/bin/activate
    pip install poetry
    poetry install
    ```

2.  **Launch!**
    ```bash
    make run
    ```

3.  **Visit:** Open your browser and navigate to `http://0.0.0.0:9999`.

The app will automatically detect your IP and start the `mtr` trace.

## 🛠️ Developer's Corner 🛠️

Want to tinker with the AI's code? Here's how you can contribute and validate your changes.

*   **Run Tests:**
    ```bash
    make test
    ```
*   **Type Check with MyPy:**
    ```bash
    make mypy
    ```
*   **Clean Up:**
    ```bash
    make clean
    ```

We keep the workflow simple. Make your changes, ensure tests and type checks pass, and you're golden.

## ⚠️ Known Constraints & Quirks ⚠️

*   **Internal Use Only:** This tool is designed for internal, trusted networks. **Do not expose it to the public internet.** It determines the target IP from request headers, which can be spoofed.
*   **`mtr` is a Must:** The server running this app *must* have the `mtr` command-line tool installed and available in its `PATH`.
*   **Linux Only:** The `mtr` command and process handling are tailored for a Linux environment.
*   **No Database, No Memory:** Job history is stored in-memory and will be lost on restart. It's ephemeral by design.

## 💻 The Tech Stack 💻

*   **Backend:** Python 3, FastAPI, Uvicorn
*   **Frontend:** Vanilla JavaScript (no frameworks), Server-Sent Events (SSE)
*   **Dependency Management:** Poetry
*   **Testing:** Pytest, MyPy
