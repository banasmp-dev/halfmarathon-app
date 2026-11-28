# app.py - Streamlit: szacowanie czasu półmaratonu
import io
import json
import os

import joblib
import boto3
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from langfuse import get_client
from langfuse.openai import OpenAI

load_dotenv()  # lokalnie z .env; na serwerze zmienne ustawia App Platform

MODEL_KEY = "models/halfmarathon_model_latest.joblib"
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

SYSTEM_PROMPT = """Wyłuskaj dane biegacza z tekstu użytkownika.
Zwróć WYŁĄCZNIE JSON z kluczami:
- "plec": "M" (mężczyzna) lub "K" (kobieta), albo null
- "wiek": liczba całkowita lat, albo null
- "czas_5km": czas na 5 km jako tekst "MM:SS" lub "HH:MM:SS", albo null
Jeśli danej brakuje w tekście, wstaw null. Niczego nie zgaduj."""


@st.cache_resource
def load_model():
    s3 = boto3.client(
        "s3",
        region_name=os.getenv("DO_SPACES_REGION"),
        endpoint_url=os.getenv("DO_SPACES_ENDPOINT"),
        aws_access_key_id=os.getenv("DO_SPACES_KEY"),
        aws_secret_access_key=os.getenv("DO_SPACES_SECRET"),
    )
    obj = s3.get_object(Bucket=os.getenv("DO_SPACES_BUCKET"), Key=MODEL_KEY)
    return joblib.load(io.BytesIO(obj["Body"].read()))


@st.cache_resource
def get_openai():
    return OpenAI()


def extract_runner_data(text: str) -> dict:
    resp = get_openai().chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        response_format={"type": "json_object"},
        temperature=0,
        name="extract-runner-data",
    )
    get_client().flush()
    return json.loads(resp.choices[0].message.content)


def time_to_seconds(t: str) -> int:
    parts = [int(p) for p in t.split(":")]
    if len(parts) == 2:
        parts = [0] + parts
    h, m, s = parts
    return h * 3600 + m * 60 + s


def fmt(sec: float) -> str:
    sec = int(round(sec))
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def missing_fields(data: dict) -> list:
    names = {"plec": "płeć", "wiek": "wiek", "czas_5km": "czas na 5 km"}
    return [label for key, label in names.items() if not data.get(key)]


st.title("🏃 Szacowanie czasu półmaratonu")
st.write("Przedstaw się: podaj płeć, wiek i czas na 5 km.")

text = st.text_area(
    "Twój opis",
    placeholder="Np. Jestem mężczyzną, mam 35 lat, 5 km biegam w 25 minut i 30 sekund.",
)

if st.button("Oszacuj czas"):
    if not text.strip():
        st.warning("Wpisz najpierw opis.")
        st.stop()

    try:
        data = extract_runner_data(text)
    except Exception as e:
        st.error(f"Nie udało się odczytać danych (błąd LLM): {e}")
        st.stop()

    missing = missing_fields(data)
    if missing:
        st.warning("Brakuje danych: " + ", ".join(missing) + ". Uzupełnij opis.")
        st.stop()

    try:
        plec = str(data["plec"]).upper()
        wiek = int(data["wiek"])
        czas_5km_s = time_to_seconds(str(data["czas_5km"]))
    except Exception:
        st.error("Nie rozumiem odczytanych danych. Spróbuj opisać je inaczej.")
        st.stop()

    if plec not in ("M", "K") or not 16 <= wiek <= 90 or not 600 <= czas_5km_s <= 3600:
        st.error("Dane poza zakresem modelu (wiek 16–90, czas na 5 km 10–60 min).")
        st.stop()

    X = pd.DataFrame([{"plec": plec, "wiek": wiek, "czas_5km_s": czas_5km_s}])
    pred = load_model().predict(X)[0]

    st.success(f"Szacowany czas półmaratonu: **{fmt(pred)}**")
    st.caption(f"Odczytane dane: płeć {plec}, wiek {wiek}, 5 km: {fmt(czas_5km_s)}. "
               "Typowy błąd modelu to ok. ±5 minut.")