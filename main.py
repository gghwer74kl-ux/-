
import os
import time
import requests

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 1476837325
CHANNEL = "@NN4IN"

API = f"https://api.telegram.org/bot{TOKEN}/"

step = {}
data = {}
offset = 0


def send(chat_id, text):
    requests.post(API + "sendMessage", json={
        "chat_id": chat_id,
        "text": text
    }, timeout=30)


def post_channel(message, button_text, button_url):
    keyboard = {
        "inline_keyboard": [[{
            "text": button_text,
            "url": button_url,
            "style": "success"
        }]]
    }

    response = requests.post(API + "sendMessage", json={
        "chat_id": CHANNEL,
        "text": message,
        "reply_markup": keyboard
    }, timeout=30)

    return response.json()


def handle(update):
    chat_id = update["message"]["chat"]["id"]
    user_id = update["message"]["from"]["id"]
    text = update["message"].get("text", "").strip()

    if user_id != ADMIN_ID:
        send(chat_id, "عذراً، هذا البوت خاص بالمدير فقط.")
        return

    if text == "/start":
        send(chat_id, "أهلاً بك في بوت VEX POST 💚\n\n"
                      "اكتب /post لإنشاء منشور جديد.")
        return

    if text == "/cancel":
        step.pop(user_id, None)
        data.pop(user_id, None)
        send(chat_id, "تم إلغاء إنشاء المنشور.")
        return

    if text == "/post":
        step[user_id] = "message"
        data[user_id] = {}
        send(chat_id, "أرسل نص المنشور الآن.\n\n"
                      "للإلغاء اكتب /cancel")
        return

    current = step.get(user_id)

    if current == "message":
        data[user_id]["message"] = text
        step[user_id] = "button"
        send(chat_id, "أرسل اسم الزر الذي تريده.")
        
    elif current == "button":
        data[user_id]["button"] = text
        step[user_id] = "url"
        send(chat_id, "أرسل رابط الزر، مثال:\nhttps://t.me/NN4IN")

    elif current == "url":
        if not text.startswith(("https://", "http://")):
            send(chat_id, "الرابط غير صحيح. أرسل رابطاً يبدأ بـ https://")
            return

        result = post_channel(
            data[user_id]["message"],
            data[user_id]["button"],
            text
        )

        if result.get("ok"):
            send(chat_id, "تم نشر المنشور بنجاح 💚")
        else:
            send(chat_id, "تعذر النشر: " +
                 str(result.get("description", "خطأ غير معروف")))

        step.pop(user_id, None)
        data.pop(user_id, None)


def main():
    global offset

    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    print("VEX POST Bot is running...")

    while True:
        try:
            response = requests.get(
                API + "getUpdates",
                params={"offset": offset, "timeout": 25},
                timeout=35
            ).json()

            if response.get("ok"):
                for update in response["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update:
                        handle(update)

        except Exception as error:
            print("Error:", error)
            time.sleep(5)


if __name__ == "__main__":
    main()
  
