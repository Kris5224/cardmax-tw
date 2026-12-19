#!/usr/bin/env python3
"""
CardMax TW — 官方信用卡權益自動核對與更新腳本
使用 Google AI Studio 免費 Gemini API + Google Search Grounding，
自動搜尋各台灣銀行官網最新公告，更新 rules.json 的效期、基本回饋率與備註。
"""

import datetime
import json
import os
import re
import sys
from pathlib import Path

from google import genai
from google.genai import types

RULES_PATH = Path(__file__).resolve().parent.parent / "rules.json"


def extract_json_block(text: str) -> dict:
    """從模型回覆中安全擷取 JSON 物件。"""
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    raw = m.group(1) if m else text
    return json.loads(raw)


def verify_card_with_gemini(client: genai.Client, card: dict, today: str) -> dict:
    prompt = f"""
今天是 {today}。請透過 Google 搜尋查核以下台灣信用卡的「最新官方銀行權益公告」：
- 銀行：{card['bank']}
- 卡片：{card['name']}
- 官方參考網址：{card.get('officialUrl', '')}

請只依據搜尋到的官方最新資料回傳一個 JSON 物件（不要有多餘說明），欄位如下：
{{
  "validFrom": "YYYY-MM-DD",
  "validUntil": "YYYY-MM-DD",
  "baseTw": 數字 (國內一般消費基本回饋百分比，例如 1.0),
  "baseFx": 數字 (國外一般消費基本回饋百分比，例如 2.5),
  "note": "100字內繁體中文摘要，說明目前最新加碼通路、上限與活動期間"
}}
若官網尚未公告新一期規則，請保留原本的效期與數字，並在 note 中註明「官網尚未公告新一期」。
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())],
            temperature=0.1,
        ),
    )
    parsed = extract_json_block(response.text)

    updated = dict(card)
    if re.match(r"^\d{4}-\d{2}-\d{2}$", str(parsed.get("validFrom", ""))):
        updated["validFrom"] = parsed["validFrom"]
    if re.match(r"^\d{4}-\d{2}-\d{2}$", str(parsed.get("validUntil", ""))):
        updated["validUntil"] = parsed["validUntil"]
    if isinstance(parsed.get("baseTw"), (int, float)) and 0 <= parsed["baseTw"] <= 20:
        updated["baseTw"] = round(float(parsed["baseTw"]), 2)
    if isinstance(parsed.get("baseFx"), (int, float)) and 0 <= parsed["baseFx"] <= 20:
        updated["baseFx"] = round(float(parsed["baseFx"]), 2)
    if isinstance(parsed.get("note"), str) and parsed["note"].strip():
        updated["note"] = parsed["note"].strip()

    updated["lastVerified"] = today
    return updated


def main() -> int:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("ERROR: 找不到 GEMINI_API_KEY 環境變數，請先於 Google AI Studio 取得 API Key。", file=sys.stderr)
        return 1

    data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    cards = data.get("cards", [])
    today = datetime.date.today().isoformat()
    client = genai.Client(api_key=api_key)

    updated_cards = []
    for card in cards:
        try:
            print(f"Checking {card['bank']} {card['name']} ...")
            updated_cards.append(verify_card_with_gemini(client, card, today))
        except Exception as exc:
            print(f"WARN: 更新 {card['name']} 失敗，保留舊資料：{exc}", file=sys.stderr)
            updated_cards.append(card)

    data["updatedAt"] = today
    data["cards"] = updated_cards
    RULES_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Done! rules.json updated at {today}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
