# 📌 J.A.R.V.I.S. Voice Assistant

**Created by Tanisha Goel**

## 📖 Introduction
A highly responsive virtual assistant, inspired by Iron Man's J.A.R.V.I.S., designed to understand natural language voice commands and automate daily tasks. This AI-powered assistant features a sleek, animated Iron Man-style Heads-Up Display (HUD) and uses cutting-edge tools to answer questions, play music, tell jokes, and provide system diagnostics.

## 🚀 Features
- **Voice Recognition**: Understands spoken English commands.
- **AI Brain**: Integrated with free neural network models (`g4f`) to answer queries contextually like Tony Stark's assistant.
- **Interactive UI**: A beautiful, real-time animated HUD built with Tkinter.
- **Web Automation**: Opens websites like Google, YouTube, and searches Wikipedia.
- **System Control**: Takes screenshots and reads out battery/CPU status.
- **Media Playback**: Automatically plays requested songs on YouTube.

## 🛠️ Modules & Libraries Used
- **Pyttsx3**: Offline Text-to-Speech conversion.
- **SpeechRecognition**: Recognizes voice input from the microphone.
- **Wikipedia**: Parses and reads summaries from Wikipedia.
- **psutil**: Retrieves system diagnostics (CPU, RAM, Battery).
- **g4f (GPT4Free)**: Provides the advanced AI chat completion.
- **PyAutoGui**: Used for capturing screenshots.
- **pywhatkit**: Plays music on YouTube.
- **pyjokes**: Fetches random jokes.

## ⚙️ Installation & Usage
1. Clone the repository:
   ```bash
   git clone https://github.com/tanishagoel0/Jarvis_Assistant.git
   ```
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python advanced_jarvis.py
   ```
4. **Controls**:
   - Press **Spacebar** to initialize the microphone and give a command.
   - Press **Escape** to exit the assistant.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
