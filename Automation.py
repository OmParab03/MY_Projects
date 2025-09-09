from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os

# Register Chrome as default browser for this script
chrome_path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome_path))

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIkey")

classes = [
    "zCubwf", "hgKElc", "LTKOO sy7ric", "Z0Lcw", "gsrt vk_bk FzWSb YwPHnf", "pclqee", "tw-data-text tw-text-small tw-ta",
    "IZ6rwd", "O5uR6d LTKOO", "vlzY6d", "webanswer-webanswer_tabelwebanswer-tabel", "dDoNo ikb4Bb gsrt", "sXLa0e", "LWkfe",
    "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"
]

useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36'

client = Groq(api_key=GroqAPIKey)
messages = []
Systemchatbot = [{
    "role": "system",
    "content": f"hello, I am {os.environ['Username']}, You're a content writer. You have to write content like a pro."
}]

def GoogleSearch(Topic):
    search(Topic)
    return True

def Content(Topic):
    def OpenNotpad(File):
        default_text_editor = 'notepad.exe'
        subprocess.Popen([default_text_editor, File])

    def ContentWriteAI(prompt):
        messages.append({"role": "user", "content": f"{prompt}"})
        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=Systemchatbot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )
        Answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": Answer})
        return Answer

    Topic = Topic.replace("Content ", "")
    ContentByAI = ContentWriteAI(Topic)
    file_path = rf"Data\{Topic.lower().replace('.', '')}.txt"
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(ContentByAI)
    OpenNotpad(file_path)
    return True

def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.get('chrome').open(Url4Search)
    return True

def PlayYoutube(query):
    playonyt(query)
    return True

def OpenApp(app, sess=requests.session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        print(f"[yellow]App '{app}' not found. Trying to open as website...[/yellow]")

        # Common websites
        known_websites = {
            "facebook": "https://www.facebook.com",
            "instagram": "https://www.instagram.com",
            "youtube": "https://www.youtube.com",
            "twitter": "https://www.twitter.com",
            "linkedin": "https://www.linkedin.com",
            "gmail": "https://mail.google.com",
            "whatsapp": "https://web.whatsapp.com",
            "startup": "https://www.pinterest.com",
            "gemini"  :"https://gemini.google.com/app?is_sa=1&is_sa=1&android-min-version=301356232&ios-min-version=322.0&campaign_id=bkws&utm_source=sem&utm_source=google&utm_medium=paid-media&utm_medium=cpc&utm_campaign=bkws&utm_campaign=2024enIN_gemfeb&pt=9008&mt=8&ct=p-growth-sem-bkws&gad_source=1&gad_campaignid=21252213118&gbraid=0AAAAApk5BhkVfECnAf4e0HlBQk8TY-EXZ&gclid=CjwKCAjw6s7CBhACEiwAuHQckgowtxu75qinfrQv1VGtPkmEzknqIyKkacDclDniyCHvDF52mVG_3hoCUpsQAvD_BwE&gclsrc=aw.ds",
            "chatgpt":"https://chatgpt.com/", 
        }

        if app.lower() in known_websites:
            webbrowser.get('chrome').open(known_websites[app.lower()])
            return True

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)
            return response.text if response.status_code == 200 else None

        def extract_first_link(html):
            soup = BeautifulSoup(html, 'html.parser')
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                if "/url?q=" in href:
                    clean_link = href.split("/url?q=")[1].split("&")[0]
                    return clean_link
            return None

        html = search_google(app)
        if html:
            first_link = extract_first_link(html)
            if first_link:
                webbrowser.get('chrome').open(first_link)
                return True
            else:
                print(f"[bold red]No valid links found in Google search fallback for '{app}'.[/bold red]")
        return False

def CloseApp(app):
    if "chrome" in app:
        return True
    try:
        close(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        return False

def System(command):
    def mute():
        keyboard.press_and_release("volume mute")
    def unmute():
        keyboard.press_and_release("volume down")
    def volume_up():
        keyboard.press_and_release("volume up")
    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    if command == "unmute":
        unmute()
    if command == "volume_up":
        volume_up()
    if command == "volume_down":
        volume_down()
    return True

async def TranslateAndExecute(commands: list[str]):
    funcs = []
    for command in commands:
        if command.startswith("open "):
            fun = asyncio.to_thread(OpenApp, command.removeprefix("open "))
            funcs.append(fun)
        elif command.startswith("close "):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close "))
            funcs.append(fun)
        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYoutube, command.removeprefix("play "))
            funcs.append(fun)
        elif command.startswith("content "):
            fun = asyncio.to_thread(Content, command.removeprefix("content "))
            funcs.append(fun)
        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch, command.removeprefix("google search "))
            funcs.append(fun)
        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(YouTubeSearch, command.removeprefix("youtube search "))
            funcs.append(fun)
        elif command.startswith("system "):
            fun = asyncio.to_thread(System, command.removeprefix("system "))
            funcs.append(fun)
        else:
            print(f"[bold red]No function found for: {command}[/bold red]")

    results = await asyncio.gather(*funcs)
    for result in results:
        if isinstance(result, str):
            yield result
        else:
            yield result

async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True

if __name__=="__main__":
    asyncio.run(Automation(["open instagram","play jony-baby love" ,"open facebook"]))
