# python -m pip install requests
"""
TTS 2.0 单向流式 + SSML：教学用拼音「o」轻声（ph=o5，拖长音）。
phoneme 子节点须为汉字；语速拉到最慢 + 语音指令要求拖长。
"""
import base64
import json
import os
import sys
import time
import uuid
from pathlib import Path

import requests

URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"
SPEAKER = "zh_female_gaolengyujie_uranus_bigtts "
OUT_FILE = Path("tts") / "pinyin_o5.mp3"

# 轻声 = 调号 5；汉字仅占位，实际读音由 ph 决定
SSML_PINYIN_O = """<speak>
  <phoneme alphabet="py" ph="o5">哦</phoneme>
</speak>"""


def play_mp3(path: Path) -> None:
	path = path.resolve()
	if not path.is_file() or path.stat().st_size <= 0:
		raise RuntimeError(f"无可播放文件: {path}")
	if sys.platform == "win32":
		os.startfile(str(path))  # noqa: S606
	elif sys.platform == "darwin":
		os.system(f'open "{path}"')
	else:
		os.system(f'xdg-open "{path}"')


def build_payload(ssml: str) -> dict:
	additions = json.dumps(
		{
			# SSML 生效必须为 false
			"disable_markdown_filter": False,
		},
		ensure_ascii=False,
	)
	return {
		"user": {"uid": "hanzi-pinyin-o"},
		"req_params": {
			"text": "拼音 o 轻声",
			"ssml": ssml,
			"speaker": SPEAKER,
			# 表现力版更听语音指令；标准版也可传，效果弱一些
			"model": "seed-tts-2.0-expressive",
			"context_texts": [
				"这是给小朋友学拼音的示范，请用轻声读韵母 o，并拖长、放慢读清楚。"
			],
			"additions": additions,
			"audio_params": {
				"format": "mp3",
				"sample_rate": 24000,
				# -50 约为 0.5 倍速，教学拖长音
				"speech_rate": -50,
			},
		},
	}


def synthesize_ssml(ssml: str) -> bytes:
	api_key = os.environ.get("VOLCENGINE_SPEECH_API_KEY", "").strip()
	if not api_key:
		raise RuntimeError("请设置环境变量 VOLCENGINE_SPEECH_API_KEY")

	headers = {
		"X-Api-Key": api_key,
		"X-Api-Resource-Id": "seed-tts-2.0",
		"X-Api-Request-Id": str(uuid.uuid4()),
		"Content-Type": "application/json",
		"Connection": "keep-alive",
	}
	payload = build_payload(ssml)
	audio = bytearray()

	with requests.Session() as session:
		with session.post(URL, headers=headers, json=payload, stream=True, timeout=60) as resp:
			resp.raise_for_status()
			for line in resp.iter_lines(decode_unicode=True):
				if not line:
					continue
				frame = json.loads(line)
				code = int(frame.get("code") or 0)
				if code == 0 and frame.get("data"):
					audio.extend(base64.b64decode(frame["data"]))
				elif code == 20000000:
					break
				elif code > 0:
					raise RuntimeError(frame)

	if not audio:
		raise RuntimeError("未收到音频数据")
	return bytes(audio)


def main() -> None:
	data = synthesize_ssml(SSML_PINYIN_O)
	OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
	OUT_FILE.write_bytes(data)
	print(f"已保存: {OUT_FILE.resolve()} ({len(data) / 1024:.1f} KB)")
	play_mp3(OUT_FILE)
	time.sleep(0.4)


if __name__ == "__main__":
	main()
