import tkinter as tk
import threading
import pyttsx3
import datetime
import speech_recognition as sr
import wikipedia
import webbrowser as wb
import os, psutil, pyautogui, pyjokes, pywhatkit, time, math, random
import g4f

class JarvisHUD:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S.")
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg="black")
        self.w = self.root.winfo_screenwidth()
        self.h = self.root.winfo_screenheight()
        self.cx, self.cy = self.w // 2, self.h // 2

        self.canvas = tk.Canvas(root, bg='#020810', highlightthickness=0, width=self.w, height=self.h)
        self.canvas.pack()

        # State
        self.is_listening = False
        self.stop_event = threading.Event()
        self.log_messages = []
        self.a1 = self.a2 = self.a3 = self.a4 = 0
        self.pulse = 0
        self.pulse_dir = 1
        self.particles = [{"x": random.randint(0, self.w), "y": random.randint(0, self.h),
                           "dx": random.uniform(-0.5, 0.5), "dy": random.uniform(-0.5, 0.5),
                           "size": random.randint(1, 3)} for _ in range(60)]

        # TTS
        self.engine = pyttsx3.init()
        try: self.engine.setProperty('voice', self.engine.getProperty('voices')[0].id)
        except: pass
        self.engine.setProperty('rate', 165)
        self.engine.setProperty('volume', 1.0)

        # HUD text elements
        self.status_text = self.canvas.create_text(self.cx, self.cy - 12, text="SYSTEM READY",
            fill="#00e5ff", font=("Consolas", 28, "bold"))
        self.sub_text = self.canvas.create_text(self.cx, self.cy + 28, text="Press SPACE to Start  |  ESC to Exit",
            fill="#00bfa5", font=("Consolas", 13))

        # Top bar
        self.canvas.create_text(self.w // 2, 18, text="━━━ J.A.R.V.I.S. TACTICAL INTERFACE v3.0 ━━━",
            fill="#0055aa", font=("Consolas", 11))
        self.canvas.create_text(60, 18, text="STARK INDUSTRIES", fill="#004488",
            font=("Consolas", 10, "bold"), anchor="w")
        self.time_display = self.canvas.create_text(self.w - 60, 18, text="", fill="#004488",
            font=("Consolas", 10), anchor="e")

        self.root.bind("<Escape>", lambda e: self.exit_app())
        self.root.bind("<space>", lambda e: self.start_jarvis_thread())

        self.animate()
        self.update_clock()
        self.update_stats()

    # ── DRAWING ──
    def arc(self, r, start, ext, color, w, dash=None, tag="dyn"):
        kw = {"start": start, "extent": ext, "outline": color, "style": tk.ARC, "width": w, "tags": tag}
        if dash: kw["dash"] = dash
        self.canvas.create_arc(self.cx-r, self.cy-r, self.cx+r, self.cy+r, **kw)

    def animate(self):
        self.canvas.delete("dyn")
        self.a1 = (self.a1 + 1.2) % 360
        self.a2 = (self.a2 - 2.5) % 360
        self.a3 = (self.a3 + 4) % 360
        self.a4 = (self.a4 - 0.6) % 360
        self.pulse += 1.2 * self.pulse_dir
        if self.pulse >= 18 or self.pulse <= 0: self.pulse_dir *= -1

        # Floating particles
        for p in self.particles:
            p["x"] += p["dx"]; p["y"] += p["dy"]
            if p["x"] < 0 or p["x"] > self.w: p["dx"] *= -1
            if p["y"] < 0 or p["y"] > self.h: p["dy"] *= -1
            self.canvas.create_oval(p["x"], p["y"], p["x"]+p["size"], p["y"]+p["size"],
                fill="#003355", outline="", tags="dyn")

        # Outer ring 1 - dashed slow
        self.arc(280, self.a4, 300, "#002266", 2, dash=(12, 8))
        # Outer ring 2 - twin arcs
        self.arc(255, self.a2, 140, "#0066cc", 3)
        self.arc(255, self.a2+180, 140, "#0066cc", 3)
        # Middle ring - fast cyan
        self.arc(230, self.a3, 240, "#00ccff", 2, dash=(4, 8))
        # Inner ring - main glow
        self.arc(205, self.a1, 320, "#00e5ff", 4)

        # Core circle
        cr = 175 + (self.pulse if self.is_listening else 0)
        self.canvas.create_oval(self.cx-cr, self.cy-cr, self.cx+cr, self.cy+cr,
            outline="#003366", width=2, tags="dyn")
        # Inner glow
        ig = 160 + (self.pulse * 0.5 if self.is_listening else 0)
        self.canvas.create_oval(self.cx-ig, self.cy-ig, self.cx+ig, self.cy+ig,
            outline="#001133", width=1, dash=(3, 6), tags="dyn")

        # Tick marks around outer ring
        for i in range(72):
            ang = math.radians(i * 5 + self.a4)
            r1, r2 = 285, 295 if i % 6 == 0 else 290
            x1 = self.cx + r1 * math.cos(ang); y1 = self.cy - r1 * math.sin(ang)
            x2 = self.cx + r2 * math.cos(ang); y2 = self.cy - r2 * math.sin(ang)
            self.canvas.create_line(x1, y1, x2, y2, fill="#003366", width=1, tags="dyn")

        # Crosshairs
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            x1 = self.cx + dx * 305; y1 = self.cy + dy * 305
            x2 = self.cx + dx * 340; y2 = self.cy + dy * 340
            self.canvas.create_line(x1, y1, x2, y2, fill="#00e5ff", width=2, tags="dyn")

        # Corner brackets
        s = 40
        for sx, sy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
            bx = self.cx + sx * 310; by = self.cy + sy * 310
            self.canvas.create_line(bx, by, bx + sx*s, by, fill="#0066cc", width=2, tags="dyn")
            self.canvas.create_line(bx, by, bx, by + sy*s, fill="#0066cc", width=2, tags="dyn")

        self.canvas.tag_raise(self.status_text)
        self.canvas.tag_raise(self.sub_text)
        self.root.after(33, self.animate)

    def update_clock(self):
        now = datetime.datetime.now().strftime("%H:%M:%S  |  %d %b %Y")
        self.canvas.itemconfig(self.time_display, text=now)
        self.root.after(1000, self.update_clock)

    def update_stats(self):
        self.canvas.delete("stats")
        x, y = self.w - 320, 60
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory()
        batt = psutil.sensors_battery()

        self.canvas.create_text(x, y, text="┌─ SYSTEM DIAGNOSTICS ─┐", fill="#00e5ff",
            font=("Consolas", 13, "bold"), anchor="w", tags="stats")
        y += 35
        # CPU bar
        self.canvas.create_text(x, y, text=f"  CPU    {cpu:5.1f}%", fill="#00bcd4",
            font=("Consolas", 12), anchor="w", tags="stats")
        y += 18
        self.canvas.create_rectangle(x+10, y, x+260, y+8, outline="#003344", tags="stats")
        self.canvas.create_rectangle(x+10, y, x+10+(cpu*2.5), y+8, fill="#00e5ff", outline="", tags="stats")
        y += 25
        # RAM bar
        self.canvas.create_text(x, y, text=f"  RAM    {ram.percent:5.1f}%", fill="#00bcd4",
            font=("Consolas", 12), anchor="w", tags="stats")
        y += 18
        self.canvas.create_rectangle(x+10, y, x+260, y+8, outline="#003344", tags="stats")
        self.canvas.create_rectangle(x+10, y, x+10+(ram.percent*2.5), y+8, fill="#26c6da", outline="", tags="stats")
        y += 25
        # Battery
        if batt:
            plug = "⚡ CHARGING" if batt.power_plugged else "🔋 BATTERY"
            self.canvas.create_text(x, y, text=f"  {plug}  {batt.percent}%", fill="#00bcd4",
                font=("Consolas", 12), anchor="w", tags="stats")
            y += 18
            self.canvas.create_rectangle(x+10, y, x+260, y+8, outline="#003344", tags="stats")
            col = "#00e676" if batt.percent > 40 else "#ffab00" if batt.percent > 15 else "#ff1744"
            self.canvas.create_rectangle(x+10, y, x+10+(batt.percent*2.5), y+8, fill=col, outline="", tags="stats")

        # Bottom decorative EQ
        y += 40
        self.canvas.create_text(x, y, text="  NEURAL ACTIVITY", fill="#005577",
            font=("Consolas", 10), anchor="w", tags="stats")
        y += 20
        for i in range(16):
            h = random.randint(5, 45) if self.is_listening else random.randint(3, 20)
            c = "#00e5ff" if self.is_listening else "#003355"
            self.canvas.create_rectangle(x+15+i*16, y-h, x+25+i*16, y, fill=c, outline="", tags="stats")

        self.canvas.create_text(x, y+30, text="└──────────────────────┘", fill="#003344",
            font=("Consolas", 13), anchor="w", tags="stats")
        self.root.after(800, self.update_stats)

    # ── LOG PANEL ──
    def log_gui(self, role, msg):
        self.log_messages.append({"role": role, "text": msg})
        if len(self.log_messages) > 10: self.log_messages.pop(0)
        self.draw_logs()

    def draw_logs(self):
        self.canvas.delete("logs")
        x, y = 40, 60
        self.canvas.create_text(x, y, text="┌─ COMMUNICATION LOG ──────────────────┐",
            fill="#00e5ff", font=("Consolas", 13, "bold"), anchor="w", tags="logs")
        y += 30
        for msg in self.log_messages[-8:]:
            role, text = msg["role"], msg["text"].replace('*','').replace('#','')
            color = "#ffeb3b" if role == "You" else "#00e5ff" if role == "J.A.R.V.I.S." else "#ff5252"
            prefix = f"  {role}: "
            # Word wrap at 50 chars
            words = text.split()
            lines, line = [], []
            length = 0
            for w in words:
                if length + len(w) > 50:
                    lines.append(" ".join(line))
                    line, length = [w], len(w)
                else:
                    line.append(w)
                    length += len(w) + 1
            if line: lines.append(" ".join(line))
            for i, ln in enumerate(lines[:4]):
                display = prefix + ln if i == 0 else " " * len(prefix) + ln
                self.canvas.create_text(x, y, text=display, fill=color,
                    font=("Consolas", 11), anchor="w", tags="logs")
                y += 18
            if len(lines) > 4:
                self.canvas.create_text(x, y, text=" " * len(prefix) + "...",
                    fill=color, font=("Consolas", 11), anchor="w", tags="logs")
                y += 18
            y += 8
        self.canvas.create_text(x, y, text="└──────────────────────────────────────┘",
            fill="#003344", font=("Consolas", 13), anchor="w", tags="logs")
        self.root.update()

    # ── STATUS ──
    def update_status(self, main, sub="", color="#00e5ff"):
        self.canvas.itemconfig(self.status_text, text=main, fill=color)
        if sub: self.canvas.itemconfig(self.sub_text, text=sub)
        self.root.update()

    def speak(self, text, log=True):
        if log: self.log_gui("J.A.R.V.I.S.", text)
        self.engine.say(text)
        self.engine.runAndWait()

    # ── VOICE ──
    def wish_me(self):
        h = datetime.datetime.now().hour
        if 4 <= h < 12: g = "Good morning, sir!"
        elif 12 <= h < 16: g = "Good afternoon, sir!"
        elif 16 <= h < 24: g = "Good evening, sir!"
        else: g = "Good night, sir!"
        self.speak(f"{g} All systems online and functioning optimally. How may I assist you?")

    def take_command(self):
        r = sr.Recognizer()
        try:
            with sr.Microphone() as src:
                self.update_status("LISTENING...", "Voice Interface Active", "#00e5ff")
                r.pause_threshold = 1
                r.adjust_for_ambient_noise(src, duration=0.5)
                try:
                    audio = r.listen(src, timeout=8, phrase_time_limit=8)
                except sr.WaitTimeoutError:
                    self.update_status("TIMEOUT", "No input detected", "#ff5252")
                    return "None"
            self.update_status("ANALYZING...", "Processing Voice Pattern", "#ffeb3b")
            query = r.recognize_google(audio, language="en-US")
            self.log_gui("You", query)
            return query.lower()
        except sr.UnknownValueError:
            self.update_status("ERROR", "Could not understand", "#ff5252")
            return "None"
        except sr.RequestError:
            self.speak("Network error. Check your connection.", log=False)
            return "None"
        except Exception as e:
            self.log_gui("System", f"Error: {e}")
            time.sleep(1)
            return "None"

    def ask_ai(self, query):
        self.update_status("THINKING...", "Neural Network Processing", "#ffeb3b")
        try:
            response = g4f.ChatCompletion.create(
                model=g4f.models.default,
                messages=[
                    {"role": "system", "content": "You are J.A.R.V.I.S., Tony Stark's AI assistant. Be helpful, precise and concise. Keep answers under 100 words."},
                    {"role": "user", "content": query}
                ],
            )
            if not isinstance(response, str):
                response = str(response)
            clean = response.replace('*', '').replace('#', '').strip()
            if clean:
                self.log_gui("J.A.R.V.I.S.", clean)
                sentences = [s.strip() for s in clean.split('.') if s.strip()]
                short = '. '.join(sentences[:3]) + '.' if len(sentences) > 3 else clean
                self.speak(short, log=False)
            else:
                self.speak("I couldn't generate a response for that.")
        except Exception as e:
            self.log_gui("System", f"AI Error: {e}")
            self.speak("Neural network encountered an error. Please try again.", log=False)

    def process_query(self, query):
        if 'time' in query:
            self.speak(f"The time is {datetime.datetime.now().strftime('%I:%M %p')}")
        elif 'date' in query:
            self.speak(f"Today is {datetime.datetime.now().strftime('%B %d, %Y')}")
        elif 'wikipedia' in query:
            self.speak("Searching Wikipedia...")
            q = query.replace("wikipedia", "").strip()
            try:
                self.speak(wikipedia.summary(q, sentences=2))
            except:
                self.speak("Could not find that on Wikipedia.")
        elif 'play' in query and 'youtube' not in query:
            song = query.replace('play', '').strip()
            self.speak(f"Playing {song}")
            pywhatkit.playonyt(song)
        elif 'open youtube' in query:
            self.speak("Opening YouTube."); wb.open("https://youtube.com")
        elif 'open google' in query:
            self.speak("Opening Google."); wb.open("https://google.com")
        elif 'joke' in query:
            self.speak(pyjokes.get_joke())
        elif 'system status' in query or 'battery' in query or 'cpu' in query:
            cpu = psutil.cpu_percent()
            batt = psutil.sensors_battery()
            bp = f"{batt.percent}%" if batt else "unavailable"
            self.speak(f"CPU at {cpu}%. Battery at {bp}.")
        elif 'screenshot' in query:
            self.speak("Capturing screen...")
            time.sleep(1)
            pyautogui.screenshot().save(os.path.join(os.path.expanduser('~'), 'Desktop', 'screenshot.png'))
            self.speak("Screenshot saved to desktop.")
        elif 'exit' in query or 'offline' in query or 'stop' in query:
            self.speak("Powering down. Goodbye, sir!")
            self.is_listening = False
            self.update_status("OFFLINE", "System Shutdown", "#ff5252")
            return False
        else:
            self.ask_ai(query)
        return True

    def jarvis_loop(self):
        self.wish_me()
        while self.is_listening and not self.stop_event.is_set():
            self.update_status("AWAITING COMMAND", "Voice Interface Ready", "#00e676")
            q = self.take_command()
            if q == "None": continue
            if not self.process_query(q):
                break

    def start_jarvis_thread(self):
        if not self.is_listening:
            self.is_listening = True
            self.update_status("BOOTING...", "Initializing Systems", "#00e5ff")
            threading.Thread(target=self.jarvis_loop, daemon=True).start()

    def exit_app(self):
        self.stop_event.set()
        self.is_listening = False
        self.root.quit()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    JarvisHUD(root)
    root.mainloop()
