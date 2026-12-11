"""Main Streamlit application entry point for VoicePolish AI."""

from html import escape
from pathlib import Path
from typing import Dict
import streamlit as st

from config import WRITING_STYLES
from database.db import clear_history, get_history, init_db, save_history
from services.auth_service import authenticate_user, register_user
from services.llm_service import polish_text
from services.stt_service import transcribe_audio
from services.tts_service import TTS_VOICES, text_to_speech


def _inject_styles() -> None:
    """Apply modern, theme-compatible CSS styling across auth and dashboard views."""
    st.markdown(
        """
        <style>
        .vp-hero {
            text-align: center;
            padding: 1.25rem 1rem 0.75rem 1rem;
        }
        .vp-title {
            font-size: 2.35rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            background: linear-gradient(135deg, #6366f1 0%, #0ea5e9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.35rem;
        }
        .vp-subtitle {
            font-size: 1.02rem;
            opacity: 0.82;
            margin-bottom: 1.25rem;
        }
        .vp-user-card {
            padding: 0.85rem 0.95rem;
            border-radius: 0.75rem;
            border: 1px solid rgba(99, 102, 241, 0.28);
            background: rgba(99, 102, 241, 0.08);
            margin-bottom: 0.75rem;
        }
        .vp-user-name {
            font-weight: 700;
            font-size: 0.98rem;
            margin-bottom: 0.15rem;
        }
        .vp-user-email {
            font-size: 0.82rem;
            opacity: 0.78;
            word-break: break-word;
        }
        div.stButton > button[kind="primary"],
        div.stFormSubmitButton > button[kind="primary"] {
            border-radius: 0.6rem;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _logout() -> None:
    """Clear the active user session and return to the login page."""
    st.session_state["user"] = None
    st.session_state["result"] = None
    st.session_state["auth_notice"] = None
    st.rerun()


def _render_auth_page() -> None:
    """Render a modern centered Login and Sign Up page."""
    st.markdown(
        """
        <div class="vp-hero">
            <div class="vp-title">VoicePolish AI</div>
            <div class="vp-subtitle">
                Turn rough voice notes or drafts into clear, natural English.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([1, 1.5, 1])
    with center_col:
        with st.container(border=True):
            login_tab, signup_tab = st.tabs(["Sign In", "Create Account"])

            with login_tab:
                with st.form("login_form"):
                    email = st.text_input(
                        "Email Address",
                        placeholder="you@example.com",
                        key="login_email",
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                        key="login_password",
                    )
                    submitted = st.form_submit_button(
                        "Sign In",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted:
                    try:
                        user = authenticate_user(email=email, password=password)
                        st.session_state["user"] = user
                        st.session_state["result"] = None
                        st.session_state["auth_notice"] = (
                            f"Welcome back, {user['full_name']}!"
                        )
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))

            with signup_tab:
                with st.form("signup_form"):
                    full_name = st.text_input(
                        "Full Name",
                        placeholder="Keerthana S",
                        key="signup_name",
                    )
                    email = st.text_input(
                        "Email Address",
                        placeholder="you@example.com",
                        key="signup_email",
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="At least 8 characters with letters & numbers",
                        key="signup_password",
                    )
                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter your password",
                        key="signup_confirm",
                    )
                    st.caption(
                        "Password must be at least 8 characters and include "
                        "both letters and numbers."
                    )
                    submitted = st.form_submit_button(
                        "Create Account",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted:
                    try:
                        user = register_user(
                            full_name=full_name,
                            email=email,
                            password=password,
                            confirm_password=confirm_password,
                        )
                        st.session_state["user"] = user
                        st.session_state["result"] = None
                        st.session_state["auth_notice"] = (
                            f"Account created! Welcome to VoicePolish AI, {user['full_name']}."
                        )
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))


def _process_and_store(
    original_text: str,
    input_type: str,
    style: str,
    voice_id: str,
    user_id: int,
) -> None:
    """Polish text with Gemini, generate speech with edge-tts, and save history."""
    with st.spinner("Polishing text with Gemini..."):
        corrected_text = polish_text(original_text, style=style)

    with st.spinner("Generating natural speech..."):
        audio_bytes = text_to_speech(corrected_text, voice=voice_id)

    save_history(
        input_type=input_type,
        style=style,
        original_text=original_text,
        corrected_text=corrected_text,
        user_id=user_id,
    )

    st.session_state["result"] = {
        "original": original_text,
        "corrected": corrected_text,
        "style": style,
        "input_type": input_type,
        "audio_bytes": audio_bytes,
    }


def _render_sidebar_settings(user: Dict) -> tuple[str, str]:
    """Render account card, logout button, and style/voice settings in the sidebar."""
    with st.sidebar:
        safe_name = escape(user["full_name"])
        safe_email = escape(user["email"])
        st.markdown(
            f"""
            <div class="vp-user-card">
                <div class="vp-user-name">{safe_name}</div>
                <div class="vp-user-email">{safe_email}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Log Out", use_container_width=True):
            _logout()

        st.divider()
        st.header("Settings")
        style = st.selectbox("Writing Style", WRITING_STYLES, index=0)
        voice_label = st.selectbox("Speech Voice", list(TTS_VOICES.keys()), index=0)
        voice_id = TTS_VOICES[voice_label]

    return style, voice_id


def _render_sidebar_history(user: Dict) -> None:
    """Render user-scoped correction history in the sidebar after tab actions run."""
    with st.sidebar:
        st.divider()
        st.header("History")
        entries = get_history(limit=15, user_id=user["id"])

        if not entries:
            st.caption("No history yet. Polish speech or text to see past runs here.")
            return

        if st.button("Clear History", use_container_width=True):
            clear_history(user_id=user["id"])
            st.rerun()

        for item in entries:
            label = f"{item['style']} ({item['input_type']}) · {item['created_at']}"
            with st.expander(label):
                st.markdown("**Original:**")
                st.write(item["original_text"])
                st.markdown("**Corrected:**")
                st.write(item["corrected_text"])


def _render_voice_tab(style: str, voice_id: str, user_id: int) -> None:
    """Render the microphone recording and audio upload tab."""
    source = st.radio(
        "Choose audio source",
        ["Record with Microphone", "Upload Audio File"],
        horizontal=True,
    )

    if source == "Record with Microphone":
        audio_file = st.audio_input("Record your voice")
    else:
        audio_file = st.file_uploader(
            "Upload an audio file",
            type=["wav", "mp3", "m4a", "webm", "ogg"],
        )

    if st.button("Transcribe & Polish", type="primary"):
        if audio_file is None:
            st.warning("Please record audio or upload an audio file first.")
            return

        suffix = Path(audio_file.name).suffix or ".wav"
        try:
            with st.spinner("Transcribing audio with local Whisper..."):
                transcript = transcribe_audio(audio_file.getvalue(), suffix=suffix)
            _process_and_store(
                original_text=transcript,
                input_type="audio",
                style=style,
                voice_id=voice_id,
                user_id=user_id,
            )
        except Exception as exc:
            st.error(f"Could not process audio: {exc}")


def _render_text_tab(style: str, voice_id: str, user_id: int) -> None:
    """Render the direct text input tab."""
    user_text = st.text_area(
        "Enter text to polish",
        height=160,
        placeholder="Type or paste a sentence or paragraph here...",
    )

    if st.button("Polish Text", type="primary"):
        if not user_text.strip():
            st.warning("Please enter some text before clicking Polish Text.")
            return

        try:
            _process_and_store(
                original_text=user_text.strip(),
                input_type="text",
                style=style,
                voice_id=voice_id,
                user_id=user_id,
            )
        except Exception as exc:
            st.error(f"Could not polish text: {exc}")


def _render_results() -> None:
    """Display original vs. corrected text side by side and play TTS audio."""
    result = st.session_state.get("result")
    if not result:
        return

    st.divider()
    st.subheader(f"Comparison ({result['style']} Style)")

    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("**Original Text**")
        st.info(result["original"])
    with right_col:
        st.markdown("**Corrected Text**")
        st.success(result["corrected"])

    st.subheader("Listen to Corrected Speech")
    st.audio(result["audio_bytes"], format="audio/mp3")
    st.download_button(
        label="Download Audio (.mp3)",
        data=result["audio_bytes"],
        file_name="voicepolish_output.mp3",
        mime="audio/mpeg",
    )


def _render_dashboard(user: Dict) -> None:
    """Render the authenticated VoicePolish AI dashboard."""
    notice = st.session_state.pop("auth_notice", None)
    if notice:
        st.success(notice)

    st.markdown(
        '<div class="vp-title" style="font-size:2rem;text-align:left;">VoicePolish AI</div>',
        unsafe_allow_html=True,
    )
    st.caption("Speak or type, polish grammar & style with Gemini, and hear natural speech.")

    style, voice_id = _render_sidebar_settings(user)

    voice_tab, text_tab = st.tabs(["Voice Input", "Text Input"])
    with voice_tab:
        _render_voice_tab(style, voice_id, user["id"])
    with text_tab:
        _render_text_tab(style, voice_id, user["id"])

    _render_sidebar_history(user)
    _render_results()


def main() -> None:
    """Initialize database/session state and route between Auth and Dashboard."""
    st.set_page_config(page_title="VoicePolish AI", page_icon="🎙️", layout="wide")
    init_db()
    _inject_styles()

    st.session_state.setdefault("user", None)
    st.session_state.setdefault("result", None)
    st.session_state.setdefault("auth_notice", None)

    user = st.session_state.get("user")
    if user is None:
        _render_auth_page()
        return

    _render_dashboard(user)


if __name__ == "__main__":
    main()
