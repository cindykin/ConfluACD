# Tutorial: Running a Local MLX Model via Ollama in Claude Code

While Claude Code provides an exceptional autonomous agent experience, relying entirely on external cloud APIs can quickly become costly during intense, long-form development sessions. Running your models locally inside your machine eliminates API usage fees, guarantees total code privacy, and allows you to build, test, and iterate projects entirely offline using just your personal hardware.

This guide covers how to route Claude Code to an optimized, local machine learning model powered by Ollama on Apple Silicon chips.

---

## Installation & Initial Setup

### Step 1: Install and Initialize Claude Code
Claude Code is an agentic command-line tool developed by Anthropic. Unlike standard chat interfaces, it can autonomously navigate your file system, read and write code, execute terminal commands, and systematically debug errors directly within your local repositories.

**Open a terminal:** Press **Cmd + Space** to open Spotlight Search, type **Terminal**, and press **Enter**. A window will appear with a blinking cursor, this is where you type commands.

Copy and paste the following command into your terminal to install Claude Code:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

To verify the installation and ensure Claude Code was installed correctly, run:

```bash
claude
```

**Expected Terminal Output:**

![First page Claude Code](welcomeCC.png)


By default, Claude Code tries to communicate with external Anthropic cloud infrastructure (requiring an API key or authentication). Since our goal is to build a fully private and offline environment, exit Claude Code by typing:

```text
Type exit or press Ctrl + D to leave Claude Code.
```

**Note:** If the `claude` command is still unrecognized after a successful installation message, restart your terminal or source your config file (e.g., `source ~/.zshrc`) to refresh your environment PATH variables.

---

### Step 2: Install Ollama
Ollama serves as the local engine that hosts and executes machine learning weights natively on your hardware. You can perform the installation in one of two ways:

Copy and paste the following command into your terminal to install Claude Code:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

---

## Model Selection & Deployment

### Step 3: Discovering and Selecting Models
Ollama supports a vast library of open-source models optimized for different use cases. You can explore the complete catalog of available code and language engines at [ollama.com/search](https://ollama.com/search).

For local code development on Apple Silicon, we will use Alibaba's Qwen model, specifically the 9-billion parameter variant compiled for the MLX hardware library. This is a smaller, optimized version designed to run efficiently on local machines, since larger models require data center-level hardware. (ollama.com/library/qwen3.5)

The specific identifier for our local model is: `qwen3.5:9b-mlx`

---

## Connecting Claude Code to your Local MLX Model

To download and run the model, copy and paste the following command:

```bash
ollama launch claude --model qwen3.5:9b-mlx
```

If the model has not been downloaded yet, Ollama will start downloading it automatically. Once the download is complete, Claude Code will launch automatically and you can start chatting with the local model right away.

#### Confirm Download
Ollama will ask if you want to download the model. Select **Yes** to begin:

![Ollama downloading the Qwen model layers](Foto1.png)

#### Model Downloading Progress
Below is the progress verification display as the terminal streams and unpacks the local model database directly onto your system:

![Security confirmation and initial Ollama chat loop](Foto2.png)


#### Directory Trust Verification
After downloading the model layers, Claude Code will ask if you trust the current directory. Select yes to continue:

![Claude Code loading the local model after the launch command](Foto3.png)

#### Verifying Active Model Status
Inside Claude Code, you can verify that the local model is correctly connected. Execute the `/model` command to ensure it is using your downloaded model:

![/model command executed in Claude pointing to Qwen MLX](Foto4.png)

---

## Running Your First Task
Now that Claude Code is running on your local model, ask it to generate some code to test it out.

Type inside the agent prompt:
```text
Write a Swift hello world code, and run it.
```

#### Code Generation
Claude Code will write the code, create the necessary files, and run them for you:

![Claude Code generating the Swift code structure locally](Foto5.png)

#### Running the File Directly
After exiting Claude Code, you can confirm the file was created and run it directly in your terminal:

![Successful final execution of Hello World in Swift](Foto6.png)

The output `Hello, World!` confirms everything is working, the model ran entirely on your machine, the file was created locally, and you can execute it anytime without any internet connection or API key.

---

You now have a fully local AI development environment running on your Mac. From here, you can ask Claude Code to help you build, debug, and run any project, completely offline, privately, and at no cost.

## References

- [Qwen 9B MLX Model](https://ollama.com/library/qwen3.5:9b-mlx)
- [Ollama Download for Mac](https://ollama.com/download/mac)
- [Ollama MLX Blog Post](https://ollama.com/blog/mlx)
- [Ollama Claude Code Integration](https://docs.ollama.com/integrations/claude-code)
- [Claude Code Installation Guide](https://code.claude.com/docs/en/terminal-guide#macos-and-linux)
- [Ollama Model Library](https://ollama.com/search)