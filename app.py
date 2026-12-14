import io
import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator
from gtts import gTTS

st.set_page_config(page_title="Language Translation Tool", page_icon="🌐", layout="centered")

st.title("🌐 Language Translation Tool")
st.caption("Translate text across languages with instant output and audio pronunciation.")

LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en",
    "Hindi": "hi",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Japanese": "ja",
    "Korean": "ko",
    "Arabic": "ar",
    "Russian": "ru",
    "Portuguese": "pt",
}

MYMEMORY_LOCALE = {
    "auto": "en-US",
    "en": "en-US",
    "hi": "hi-IN",
    "es": "es-ES",
    "fr": "fr-FR",
    "de": "de-DE",
    "ja": "ja-JP",
    "ko": "ko-KR",
    "ar": "ar-SA",
    "ru": "ru-RU",
    "pt": "pt-PT",
}

col1, col2 = st.columns(2)
with col1:
    source_lang_name = st.selectbox("Source Language", list(LANGUAGES.keys()), index=0)
with col2:
    target_names = [k for k in LANGUAGES.keys() if k != "Auto Detect"]
    target_lang_name = st.selectbox("Target Language", target_names, index=1)

source_text = st.text_area(
    "Enter text to translate",
    height=150,
    placeholder="Type or paste your text here...",
)

translate_clicked = st.button("Translate", type="primary", use_container_width=True)


def translate_with_fallback(text: str, src_code: str, tgt_code: str) -> str:
    try:
        result = GoogleTranslator(source=src_code, target=tgt_code).translate(text)
        if result and result.strip():
            return result
    except Exception:
        pass

    mm_source = MYMEMORY_LOCALE.get(src_code, "en-US")
    mm_target = MYMEMORY_LOCALE.get(tgt_code, tgt_code)
    fallback_result = MyMemoryTranslator(source=mm_source, target=mm_target).translate(text)
    if fallback_result and fallback_result.strip():
        return fallback_result

    raise RuntimeError("Translation services are temporarily busy. Please try again in a few seconds.")


if translate_clicked:
    cleaned_text = source_text.strip()
    if not cleaned_text:
        st.warning("Please enter some text before translating.")
    else:
        try:
            src_code = LANGUAGES[source_lang_name]
            tgt_code = LANGUAGES[target_lang_name]

            with st.spinner("Translating..."):
                translated_text = translate_with_fallback(cleaned_text, src_code, tgt_code)

            st.subheader("Translated Output")
            st.code(translated_text, language=None)

            try:
                tts = gTTS(text=translated_text, lang=tgt_code)
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                st.audio(audio_buffer, format="audio/mp3")
            except Exception:
                st.info("Audio playback is not supported for this target language.")

        except Exception as e:
            st.error(f"Translation failed: {e}")