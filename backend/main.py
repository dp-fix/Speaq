"""
Speaq Backend - Text-to-Speech API
Menggunakan FastAPI + edge-tts untuk streaming audio MP3
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import edge_tts
import asyncio
import io
from typing import List, Optional

app = FastAPI(
    title="Speaq API",
    description="Free Text-to-Speech API powered by edge-tts",
    version="1.0.0"
)

# CORS: izinkan frontend (lokal maupun GitHub Pages) mengakses API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ MODELS ============
class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000, description="Teks yang akan diubah menjadi suara")
    voice: str = Field(..., description="ID suara neural, misal: id-ID-GadisNeural")
    rate: str = Field(default="+0%", description="Kecepatan bicara, misal: +20% atau -10%")
    pitch: str = Field(default="+0Hz", description="Tinggi nada, misal: +10Hz atau -5Hz")


class VoiceInfo(BaseModel):
    ShortName: str
    Gender: str
    Locale: str
    FriendlyName: str
    VoiceTag: dict


# ============ ENDPOINTS ============
@app.get("/")
async def root():
    return {
        "app": "Speaq API",
        "status": "running",
        "docs": "/docs"
    }


@app.get("/api/voices", response_model=List[VoiceInfo])
async def get_voices(locale: Optional[str] = None):
    """
    Mengambil daftar suara neural yang tersedia.
    Bisa difilter berdasarkan locale (misal: id-ID, en-US, en-GB).
    """
    try:
        voices = await edge_tts.list_voices()
        if locale:
            voices = [v for v in voices if v["Locale"].startswith(locale)]
        return voices
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal mengambil daftar suara: {str(e)}")


@app.post("/api/tts")
async def text_to_speech(request: TTSRequest):
    """
    Mengubah teks menjadi audio MP3 dan mengembalikannya sebagai streaming response.
    Audio diproses di memori (tidak disimpan ke disk).
    """
    try:
        # Validasi format rate & pitch
        if not request.rate.endswith("%"):
            raise HTTPException(status_code=400, detail="Format rate harus diakhiri '%', misal: +20%")
        if not request.pitch.endswith("Hz"):
            raise HTTPException(status_code=400, detail="Format pitch harus diakhiri 'Hz', misal: +10Hz")

        # Buat instance edge-tts Communicate
        communicate = edge_tts.Communicate(
            text=request.text,
            voice=request.voice,
            rate=request.rate,
            pitch=request.pitch
        )

        # Kumpulkan semua chunk audio ke buffer di memori
        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])

        audio_buffer.seek(0)

        # Streaming response sebagai MP3
        return StreamingResponse(
            audio_buffer,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speaq_output.mp3",
                "X-Content-Length": str(audio_buffer.getbuffer().nbytes)
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memproses TTS: {str(e)}")


@app.get("/api/test-voice")
async def test_voice(voice: str):
    """
    Endpoint khusus untuk tes suara: menghasilkan sampel audio pendek
    dengan teks default sesuai bahasa suara.
    """
    try:
        # Tentukan teks sampel berdasarkan locale suara
        if voice.startswith("id-"):
            sample_text = "Halo, saya adalah suara neural dari Speaq. Selamat mendengarkan."
        elif voice.startswith("en-GB"):
            sample_text = "Hello, I am a neural voice from Speaq. Nice to meet you."
        else:
            sample_text = "Hi there! I'm a neural voice powered by Speaq. How can I help you today?"

        communicate = edge_tts.Communicate(
            text=sample_text,
            voice=voice,
            rate="+0%",
            pitch="+0Hz"
        )

        audio_buffer = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])

        audio_buffer.seek(0)
        return StreamingResponse(audio_buffer, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal menghasilkan sampel suara: {str(e)}")


# ============ RUN SERVER ============
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
