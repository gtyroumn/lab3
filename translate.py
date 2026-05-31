import asyncio
import time
from googletrans import Translator, LANGUAGES

FILE_NAME = "steve_jobs.txt"
TARGET_LANG = "th"  # Thai - варіант 21

def CodeLang(lang):
    lang = lang.strip()
    if lang.lower() in LANGUAGES:
        return LANGUAGES[lang.lower()].capitalize()
    for code, name in LANGUAGES.items():
        if name.lower() == lang.lower():
            return code
    return "Мову не знайдено"

def LangDetect(txt):
    try:
        translator = Translator()
        detected = translator.detect(txt)
        return detected.lang, detected.confidence
    except Exception as e:
        return None, None

def TransLate(text, lang):
    try:
        translator = Translator()
        code = lang.strip().lower()
        if code not in LANGUAGES:
            for c, n in LANGUAGES.items():
                if n.lower() == code:
                    code = c
                    break
        result = translator.translate(text, dest=code)
        return result.text
    except Exception as e:
        return f"Помилка перекладу: {e}"

async def translate_async(sentence, lang, translator):
    try:
        result = await asyncio.to_thread(translator.translate, sentence, dest=lang)
        return result.text
    except Exception as e:
        return f"Помилка: {e}"

async def detect_async(txt, translator):
    try:
        result = await asyncio.to_thread(translator.detect, txt)
        return result.lang, result.confidence
    except Exception as e:
        return None, None

async def run_async(txt_list, lang):
    translator = Translator()
    full_text = " ".join(txt_list)
    tasks = [detect_async(full_text, translator)] + \
            [translate_async(s, lang, translator) for s in txt_list]
    results = await asyncio.gather(*tasks)
    lang_result = results[0]
    translations = results[1:]
    return lang_result, translations

# Читання файлу
try:
    with open(FILE_NAME, "r", encoding="utf-8") as f:
        text = f.read()
    print(f"Файл: {FILE_NAME}")
except Exception as e:
    print(f"Помилка читання файлу: {e}")
    exit()

# Розбивка на речення
import re
TxtList = [s.strip() for s in re.split(r'(?<=[.!?;])\s+', text) if s.strip()]

print(f"Кількість символів: {len(text)}")
print(f"Кількість речень: {len(TxtList)}")

# Визначення мови
lang_code, confidence = LangDetect(text)
lang_name = CodeLang(lang_code) if lang_code else "невідома"
print(f"\nМова оригіналу: {lang_name} ({lang_code}), confidence: {confidence}")
print(f"\nОригінальний текст:\n{text}")

target_name = CodeLang(TARGET_LANG)
print(f"\nМова перекладу: {target_name} ({TARGET_LANG})")

# Синхронний переклад
print("\n--- Синхронний переклад ---")
start = time.time()
sync_translations = [TransLate(s, TARGET_LANG) for s in TxtList]
sync_time = time.time() - start
print("\n".join(sync_translations))
print(f"\nЧас (синхронний): {sync_time:.2f} сек")

# Асинхронний переклад
print("\n--- Асинхронний переклад ---")
start = time.time()
(async_lang, async_conf), async_translations = asyncio.run(run_async(TxtList, TARGET_LANG))
async_time = time.time() - start
print("\n".join(async_translations))
print(f"\nЧас (асинхронний): {async_time:.2f} сек")