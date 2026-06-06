#!/usr/bin/env python3
import time, subprocess, datetime, threading, urllib.request, json

WAKE_TIME  = "07:10"
ALARM_FILE = "/Users/sid/projects/morning_alarm.mp3"

alarm_off = threading.Event()
alarm_off.set()

def get_pep_talk():
    try:
        data = json.dumps({
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 1000,
            "messages": [{
                "role": "user",
                "content": """You are waking up Sidhant Bastola at 7:10am.
                He is an MSc AI student at Surrey. In the last 3 days he built
                WiFi sensing, acoustic sonar, ProxiPhone haptic messaging,
                ESP32 IoT nodes, a live isometric game world driven by real
                WiFi signals, and integrated RuView CSI firmware for breathing
                detection. Today he is going to London with his ESP32 in his
                pocket to map the city's wireless landscape.

                Write a 4 sentence morning message. Warm, empathetic, human.
                Acknowledge mornings are hard. Recognise everything he is
                carrying. Gently lift him. End with one specific thing to
                look forward to today in London.
                No emojis. Speak directly to him."""
            }]
        }).encode()

        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=data,
            headers={
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
        )
        response = json.loads(urllib.request.urlopen(req).read())
        return response['content'][0]['text']
    except:
        return ("Sid, I know getting out of bed is one of the hardest things. "
                "But you built a world from radio waves this week — that is not "
                "nothing. London is waiting and your ESP32 is charged. "
                "One foot on the floor. That is all it takes right now.")

def play_alarm():
    while not alarm_off.is_set():
        subprocess.run(["afplay", ALARM_FILE, "-v", "3"])

def speak(text):
    subprocess.run(['say', '-v', 'Daniel', '-r', '160', text])

def wait_for_movement():
    print("\n  Get up and move. Alarm stops when you do.\n")
    while True:
        try:
            data = json.loads(urllib.request.urlopen(
                'http://localhost:8773/data', timeout=3).read())
            motion = data.get('csi', {}).get('motion', 0)
            std    = data.get('std', 0)
            print(f"  motion:{motion:.2f}  std:{std:.2f}", end='\r')
            if motion > 0.3 or std > 2.5:
                alarm_off.set()
                return
        except:
            time.sleep(15)
            alarm_off.set()
            return
        time.sleep(0.5)

def wake_sequence():
    print("\n  Good morning Sid. Generating your brief...\n")
    pep = get_pep_talk()
    print(f"\n  {pep}\n")

    alarm_off.clear()
    threading.Thread(target=play_alarm, daemon=True).start()

    time.sleep(2)
    speak(pep)

    wait_for_movement()

    alarm_off.set()
    speak("Good morning Sid. London is waiting.")
    print("\n  You are up. Go build something.\n")

def check_time():
    while True:
        now = datetime.datetime.now().strftime("%H:%M")
        if now == WAKE_TIME and alarm_off.is_set():
            wake_sequence()
        time.sleep(5)

print(f"\n  Alarm set for {WAKE_TIME}")
print("  Your GarageBand track will play.")
print("  Daniel will read your morning brief.")
print("  Stops only when you get up and move.\n")
check_time()
