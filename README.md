# Christward

> [!IMPORTANT]
> For transparency, this app was mainly vibe-coded using OpenAI Codex and GPT-6.2 Sol (low reasoning). 

> For God so loved the world, that he gave his only begotten Son, that whosoever believeth in him should not perish, but have everlasting life.
>
> — *John 3:16 (KJV)*

A Flask-based progressive web app for practicing Christians. Includes several versions of the Bible and other resources.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 app.py
```

Open http://127.0.0.1:5000. Starting with `python3 app.py` enables the development reloader. It restarts Flask when Python, template, or static files change. Generated chapter audio, profile data, the bundled Bible collection, and the virtual environment are excluded. Reload the browser to see frontend changes.

The translation list follows the browser's language preferences by default. Use the Language menu to choose a different language or see all translations. Theme and reading location are stored in the browser. In the reader, use the table of contents to choose a book and chapter.

Use **Save for offline** to download an entire translation to this browser. Once the service worker has installed, the library and saved translations can be reopened offline. For PWA installation and offline features, serve over HTTPS or use localhost. Installation is available through supported browsers' menus or the app's install button when offered.

Translation names, available books, and chapter numbering come from the supplied collection. See the [dataset documentation](bible-3.0/README.md) for edition details.

On your first online visit, the app creates a reading profile and shows its four-word passphrase. In Settings, you can enter another profile’s phrase to switch this browser, or replace your current profile’s phrase. Profiles are shared across browsers connected to the same server. The server stores profiles in `instance/reading.sqlite3`.

A chapter counts as read once per local calendar day after you spend at least 10 seconds on it with the page visible and scroll, or listen to at least a quarter of its audio. Reading time starts when you scroll and pauses after two minutes without another scroll. Audio time is included after at least one minute of actual playback in a chapter visit. Text reading time pauses when the app is in the background or a verse dialog is open. Audio playback continues to count while the phone is idle or locked. A current streak continues through yesterday until you read today. Reading activity on saved translations syncs when the browser reconnects. Use **Customize** to choose topical, daily, and random verse sections from the English KJV collection. The regular reader still supports the full translation catalog.

Under **Settings → Privacy**, you can independently stop tracking streaks, daily chapter completions, translation progress, each kind of reading time, and your last reading position. Turning off a setting keeps prior data. **Delete all saved stats** clears reading history, timing, and the saved position for the profile while keeping preferences. For a server-backed profile, deletion requires a connection to the server.

New and replacement passphrases use a screened version of the [Electronic Frontier Foundation long word list](https://www.eff.org/deeplinks/2016/07/new-wordlists-random-passphrases), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dice indexes, three-letter words, and selected sensitive terms were removed. Existing passphrases still work. Use **Settings → Get a new phrase** to replace one.

## Chapter audio

In Settings, choose Kokoro, eSpeak, or Edge TTS. Kokoro runs locally and makes natural voices for English, Spanish, French, Hindi, Italian, Japanese, Brazilian Portuguese, and Mandarin. eSpeak is a fast, offline option that uses voices installed on the server. Edge TTS makes natural speech online and sends chapter text to Microsoft's speech service. Install FFmpeg and the Edge TTS package in the Flask environment; install the Kokoro runtime and model files to enable Kokoro.

```sh
python3 -m pip install -r requirements-kokoro.txt
mkdir -p instance/kokoro
curl --fail --location --output instance/kokoro/kokoro-v1.0.int8.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.int8.onnx
curl --fail --location --output instance/kokoro/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin
python3 app.py
```

See the [Kokoro ONNX setup instructions](https://github.com/thewh1teagle/kokoro-onnx) and [available Kokoro voices](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md).

The first play generates a chapter and stores a tagged MP3 under `instance/chapter-audio/`. Kokoro files use a separate cache from eSpeak files. The player requests the next chapter when the current one ends, generating it if needed.

If a chapter has not been generated yet, the server renders it in the background and the player checks until it is ready. This keeps long Kokoro renders from tying up a phone's audio request. The first Kokoro render on a CPU-only server can still take a few minutes; cached chapters start right away. eSpeak or Edge TTS can be selected for faster first playback.

Under **Settings → Audiobook**, choose an engine and audio language. Kokoro and Edge TTS voice preferences travel with the reading profile. The server shares cached recordings by translation, chapter, engine, voice, and model files, including when several profiles use the same configuration.
