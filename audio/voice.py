from pathlib import Path


def arabic_scene_mp3(text: str) -> bytes | None:
    """Synthesize the displayed lines in order, in memory, on request."""
    if not text.strip():
        return None
    try:
        import edge_tts

        speech = edge_tts.Communicate(
            text, "ar-EG-SalmaNeural", connect_timeout=5, receive_timeout=10, max_retries=0
        )
        return b"".join(
            chunk["data"] for chunk in speech.stream_sync() if chunk["type"] == "audio"
        ) or None
    except Exception as error:
        # Network and service errors must leave the text and retry controls available.
        import logging

        logging.getLogger(__name__).warning("Arabic speech unavailable (%s)", type(error).__name__)
        return None


def offline_scene_audio(text: str, language: str) -> bytes | None:
    """Render plain text with a matching installed Windows voice, without pyttsx3."""
    import os
    import subprocess
    import tempfile

    if os.name != "nt" or language not in {"ar-EG", "en-US"} or not text.strip():
        return None

    # Pass the description as data, never as PowerShell or SSML.
    script = r"""
    $ErrorActionPreference = 'Stop'
    [Console]::InputEncoding = [Text.UTF8Encoding]::new($false)
    $text = [Console]::In.ReadToEnd()
    $locale = $env:VG_LOCALE
    $speaker = New-Object -ComObject SAPI.SpVoice
    $voices = foreach ($token in $speaker.GetVoices()) {
        $id = ($token.GetAttribute('Language') -split ';')[0]
        $tag = [Globalization.CultureInfo]::GetCultureInfo([Convert]::ToInt32($id,16)).Name
        if ($tag.Split('-')[0] -eq $locale.Split('-')[0]) {
            [pscustomobject]@{Token=$token; Exact=($tag -eq $locale)}
        }
    }
    foreach ($voice in ($voices | Sort-Object Exact -Descending)) {
        $stream = New-Object -ComObject SAPI.SpFileStream
        try {
            $speaker = New-Object -ComObject SAPI.SpVoice
            $speaker.Voice = $voice.Token
            $stream.Open($env:VG_OUTPUT, 3, $false)
            $speaker.AudioOutputStream = $stream
            $null = $speaker.Speak($text, 16)
            exit 0
        } catch { continue } finally { $stream.Close() }
    }
    exit 1
    """
    try:
        with tempfile.TemporaryDirectory(prefix="vg-voice-") as folder:
            path = Path(folder) / "speech.wav"
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
                env={**os.environ, "VG_LOCALE": language, "VG_OUTPUT": str(path)},
                input=text.encode("utf-8"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
                timeout=12,
            )
            if result.returncode == 0 and path.is_file():
                wav = path.read_bytes()
                if len(wav) > 44 and wav[:4] == b"RIFF" and wav[8:12] == b"WAVE":
                    return wav
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None
