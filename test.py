# python -m pip install requests
import base64
import json
import os
import sys
import time
import uuid
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

import requests

SAMPLE_RATE = 24000
GAP_MS = 2000


def play_audio(path: Path) -> None:
	"""用系统默认播放器打开音频（Windows 无额外依赖）。"""
	path = path.resolve()
	if not path.is_file() or path.stat().st_size <= 0:
		raise RuntimeError(f"无可播放文件: {path}")
	if sys.platform == "win32":
		os.startfile(str(path))  # noqa: S606
	elif sys.platform == "darwin":
		os.system(f'open "{path}"')
	else:
		os.system(f'xdg-open "{path}"')


def build_instructions():
	"""五声分次合成共用同一套指令，强调「同一韵母连续五调」。"""
	return [
		"你是一位汉语拼音教师，正在教小朋友学习汉语拼音。",
		"这是同一个单韵母『喔』(o) 的连续五声范读中的一调："
		"音色、音量、口型、音长必须与其它四声完全一致，只靠音高曲线区分声调，"
		"听感上要像同一个人一口气连续发出的五个调，而不是五段不同的录音。",
		"请用清晰、亲切、耐心的教学语气范读，把音节读慢、读准，方便学生跟读。",
		"只发 SSML phoneme 指定的那一个汉语音节，只读一遍；"
		"禁止念出英文字母名（如英文字母 O、哦、欧的字母念法），"
		"禁止在音节前后再带一个字母音、拼音名或解释声；"
		"禁止把单韵母读成复韵母或加韵尾。",
		"当前音节是单韵母『喔』（圆唇、舌面后部隆起），"
		"全程嘴型固定，只靠音高变化表调，不要用张嘴合嘴来「做声调」。",
		"一声『喔』：像轻轻拉长的『喔』，不要读成『欧』；起音即高、平直可略拖长，收尾干净，不要拖出第二个音。",
		"声调规则（口诀：一声平、二声扬、三声拐弯、四声降）："
		"一声、二声、三声的开音（起音音高）必须一样高——都与一声起音同高，不要从中音或低音起；"
		"一声——起音即高，全程平直不降不升；"
		"二声——开音与一声同高，再继续上扬到更高，升程要听得清（不要中起）；"
		"三声——开音与一声同高，先降到低再升起（教学可略夸张拐弯），低点要稳住（不要低起）；"
		"四声——高起后快速下降到低，短促有力；轻声——短轻弱。",
		"请严格按 phoneme 的 ph 末位调号（1–5）套用上述规则，除该音节外不要发出任何多余音。",
	]


def synthesize_tone_pcm(
	session: requests.Session,
	url: str,
	headers: dict,
	tone: int,
	session_id: str,
) -> bytes:
	"""
	合成单调音节为 PCM。
	同一 session_id 串行请求（火山文档：关联同一上下文的多次合成），
	保证五调音色连贯；调间间隔不靠 SSML <break/>，改在本地拼静音。
	"""
	ssml_text = f"""
	<speak>
		<phoneme alphabet="py" ph="o{tone}">喔</phoneme>
	</speak>
	"""
	body = {
		"ssml": ssml_text,
		"model_id": "doubao-seed-tts-3.0",
		"language_code": "zh",
		"enable_subtitle": False,
		# 尾静音交给本地拼接，避免各段末尾静音长短不一
		"silence_duration": 0,
		# 文档：关联同一段上下文的多次串行合成
		"session_id": session_id,
		"output_format": {
			"format": "mp3",
			"sample_rate": SAMPLE_RATE,
		},
		"voice_settings": {
			"speed": 0.8,
			"volume": 1.0,
			"pitch": 0,
			"instructions": build_instructions(),
		},
	}
	req_headers = {
		**headers,
		"Content-Type": "application/json",
		"X-Request-Id": str(uuid.uuid4()),
	}
	chunks = []
	with session.post(url, headers=req_headers, json=body, stream=True, timeout=60) as response:
		response.raise_for_status()
		finished = False
		for line in response.iter_lines():
			if not line.strip():
				continue
			frame = json.loads(line)
			if frame["event"] == "audio":
				chunks.append(base64.b64decode(frame["audio"], validate=True))
			elif frame["event"] == "error":
				raise RuntimeError(frame["error"])
			elif frame["event"] == "final":
				finished = frame["is_final"] is True and frame["reason"] == "TTS_STREAM_FINAL_REASON_CLOSED"
		if not finished or not chunks:
			raise RuntimeError(f"音频流不完整（o{tone}）")
	return b"".join(chunks)


def pcm_silence(ms: int) -> bytes:
	"""16-bit mono PCM 静音。"""
	n = int(SAMPLE_RATE * ms / 1000)
	return b"\x00\x00" * n


def write_wav(path: Path, pcm: bytes) -> None:
	with wave.open(str(path), "wb") as wf:
		wf.setnchannels(1)
		wf.setsampwidth(2)
		wf.setframerate(SAMPLE_RATE)
		wf.writeframes(pcm)


def main():
	voice_id = "multi_female_tuanzi_v3_uranus_bigtts"
	url = f"https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming"
	headers = {"X-Api-Key": "c9deb229-3307-441a-8776-9192d0f695fa"}
	tones = (1, 2, 3, 4, 5)
	# 同一上下文：五调共享 session_id，音色更连贯
	session_id = str(uuid.uuid4())

	with TemporaryDirectory(dir=".") as tmp, requests.Session() as session:
		parts = []
		for i, tone in enumerate(tones):
			print(f"合成 o{tone} … session={session_id[:8]}")
			parts.append(synthesize_tone_pcm(session, url, headers, tone, session_id))
			if i < len(tones) - 1:
				parts.append(pcm_silence(GAP_MS))

		partial = Path(tmp) / "speech.wav"
		write_wav(partial, b"".join(parts))
		out = Path("speech.wav").resolve()
		partial.replace(out)
		print(f"已保存: {out}")
		play_audio(out)
		time.sleep(0.4)


if __name__ == "__main__":
	main()
