import csv
import io
import os
from datetime import datetime
from zoneinfo import ZoneInfo
import requests

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
CSV_URL = os.environ["DASHBOARD_CSV_URL"]


def ambil_data_csv(url: str) -> list[dict]:
  resp = requests.get(url, timeout=25)
  resp.raise_for_status()
  resp.encoding = "utf-8-sig"
  reader = csv.DictReader(io.StringIO(resp.text))
  return list(reader)


def susun_laporan(rows: list[dict]) -> str:
  status_total_order = {"OGP", "CANCEL", "DONE", "INPUT ORDER", "JT"}

  def get_status(row: dict) -> str:
    return (row.get("STATUS DELIVERY") or "").strip().upper()

  total_order = sum(1 for r in rows if get_status(r) in status_total_order)
  input_cnt = sum(1 for r in rows if get_status(r) == "INPUT ORDER")
  jt_cnt = sum(1 for r in rows if get_status(r) == "JT")
  ogp_cnt = sum(1 for r in rows if get_status(r) == "OGP")
  done_cnt = sum(1 for r in rows if get_status(r) == "DONE")
  cancel_cnt = sum(1 for r in rows if get_status(r) == "CANCEL")

  persen_done = (done_cnt / total_order * 100) if total_order else 0.0
  waktu_wib = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%d %b %Y %H:%M WIB")

  return (
      "<b>📊 Laporan Delivery Project Diskominfo Kota Probolinggo</b>\n"
      f"<i>Update: {waktu_wib}</i>\n\n"
      f"• <b>Total Order:</b> {total_order}\n"
      f"• <b>Input Order:</b> {input_cnt}\n"
      f"• <b>JT (Jaringan):</b> {jt_cnt}\n"
      f"• <b>OGP:</b> {ogp_cnt}\n"
      f"• <b>Done Total:</b> {done_cnt} ({persen_done:.1f}%)\n"
      f"• <b>Cancel:</b> {cancel_cnt}\n\n"
      '🔗 <a href="https://dediriant3-a11y.github.io/probolinggo/">Buka Dashboard</a>'
  )


def kirim_telegram(pesan: str):
  url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
  payload = {
      "chat_id": CHAT_ID,
      "text": pesan,
      "parse_mode": "HTML",
      "disable_web_page_preview": True,
  }
  resp = requests.post(url, json=payload, timeout=20)
  resp.raise_for_status()


if __name__ == "__main__":
  data = ambil_data_csv(CSV_URL)
  teks = susun_laporan(data)
  kirim_telegram(teks)
  print("Laporan berhasil dikirim ke grup Telegram.")