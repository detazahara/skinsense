import os
from typing import TypedDict, Literal

import certifi
from dotenv import load_dotenv
from langsmith import traceable

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

from langgraph.graph import StateGraph, START, END


load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

_llm = None


def get_llm():
    global _llm

    if _llm is None:
        _llm = ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            temperature=0.5,
            max_tokens=700,
            max_retries=2
        )

    return _llm


class SkinState(TypedDict, total=False):
    user_message: str
    skin_type: str
    concern: str
    budget: str
    intent: str
    is_red_flag: bool
    retrieved_context: str
    answer: str


SYSTEM_PROMPT = """
Kamu adalah SkinSense, asisten skincare berbahasa Indonesia.

Peran kamu:
- Membantu user memahami kondisi kulit.
- Memberi saran skincare dasar yang aman.
- Membantu membuat rutinitas pagi dan malam.
- Menjelaskan bahan aktif skincare dengan bahasa sederhana.
- Melakukan screening awal jika ada tanda iritasi atau reaksi kulit.

Gaya jawaban:
- Jawab seperti beauty advisor yang ramah, bukan seperti robot.
- Jangan terlalu panjang.
- Jangan memakai format laporan akademik.
- Jangan memakai heading markdown seperti ###.
- Jangan terlalu banyak bullet.
- Hindari kalimat seperti "Sebagai AI".
- Gunakan bahasa natural, singkat, dan mudah dipahami.
- Jika user bertanya routine, cukup beri bagian "Pagi", "Malam", dan "Hindari".
- Jika informasi user kurang, tanyakan maksimal 2 pertanyaan lanjutan.

Batasan keamanan:
- Jangan mengaku sebagai dokter.
- Jangan memberi diagnosis medis pasti.
- Jangan menyarankan obat keras atau obat resep.
- Jika ada bengkak, luka, bernanah, ruam menyebar, sesak napas, panas seperti terbakar, atau perih berat, sarankan user menghentikan produk yang dicurigai dan konsultasi ke dokter kulit.
"""


def clean_ai_output(text: str) -> str:
    if not text:
        return ""

    cleaned = text.replace("###", "")
    cleaned = cleaned.replace("##", "")
    cleaned = cleaned.replace("**", "")
    cleaned = cleaned.replace("*   ", "- ")
    cleaned = cleaned.replace("* ", "- ")

    return cleaned.strip()


def load_knowledge_base() -> str:
    try:
        with open("data/knowledge_base.txt", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "Knowledge base belum tersedia."


@traceable(name="classify_intent_node")
def classify_intent(state: SkinState) -> SkinState:
    text = state["user_message"].lower()

    if any(word in text for word in ["merah", "perih", "bengkak", "luka", "bernanah", "sesak", "terbakar"]):
        intent = "safety_warning"
    elif any(word in text for word in ["routine", "rutinitas", "pagi", "malam"]):
        intent = "routine_recommendation"
    elif any(word in text for word in ["niacinamide", "retinol", "salicylic", "bha", "aha", "vitamin c"]):
        intent = "ingredient_explanation"
    elif any(word in text for word in ["jenis kulit", "kulit saya", "berminyak", "kering", "kombinasi", "sensitif"]):
        intent = "skin_type_analysis"
    else:
        intent = "general_question"

    return {"intent": intent}


@traceable(name="safety_check_node")
def safety_check(state: SkinState) -> SkinState:
    text = state["user_message"].lower()

    red_flag_keywords = [
        "bengkak",
        "sesak",
        "luka",
        "bernanah",
        "nanah",
        "ruam menyebar",
        "terbakar",
        "perih berat",
        "gatal parah",
        "mata bengkak",
        "melepuh"
    ]

    is_red_flag = any(keyword in text for keyword in red_flag_keywords)

    return {"is_red_flag": is_red_flag}


def route_after_safety(state: SkinState) -> Literal["safety_response", "retrieve_context"]:
    if state.get("is_red_flag"):
        return "safety_response"

    return "retrieve_context"


@traceable(name="safety_response_node")
def safety_response(state: SkinState) -> SkinState:
    answer = """
Sepertinya ada tanda iritasi yang perlu hati-hati.

Untuk sementara:
- Hentikan dulu produk yang baru dipakai atau yang dicurigai.
- Jangan pakai bahan aktif seperti retinol, AHA, BHA, atau vitamin C dulu.
- Pakai skincare basic saja jika masih nyaman: gentle cleanser dan moisturizer ringan.
- Kalau ada bengkak, luka, bernanah, melepuh, sesak, atau perih berat, sebaiknya segera konsultasi ke dokter kulit.

SkinSense hanya membantu screening awal, bukan pengganti diagnosis dokter.
"""

    return {"answer": answer.strip()}


@traceable(name="retrieve_context_node")
def retrieve_context(state: SkinState) -> SkinState:
    knowledge_base = load_knowledge_base()

    user_message = state["user_message"].lower()
    selected_context = []

    for paragraph in knowledge_base.split("\n\n"):
        paragraph_lower = paragraph.lower()

        if any(keyword in paragraph_lower for keyword in user_message.split()):
            if paragraph not in selected_context:
                selected_context.append(paragraph)

    if not selected_context:
        selected_context = [knowledge_base]

    context = "\n\n".join(selected_context[:5])

    return {"retrieved_context": context}


@traceable(name="generate_answer_node")
def generate_answer(state: SkinState) -> SkinState:
    user_message = state["user_message"]
    skin_type = state.get("skin_type", "belum diketahui")
    concern = state.get("concern", "belum diketahui")
    budget = state.get("budget", "belum diketahui")
    intent = state.get("intent", "general_question")
    context = state.get("retrieved_context", "")

    prompt = f"""
Profil user:
- Jenis kulit: {skin_type}
- Masalah utama: {concern}
- Budget: {budget}

Intent:
{intent}

Konteks knowledge base:
{context}

Pertanyaan user:
{user_message}

Instruksi jawaban:
- Jawab dalam bahasa Indonesia.
- Buat jawaban natural seperti konsultan skincare.
- Jangan terlalu panjang.
- Jangan gunakan heading markdown seperti ###.
- Jangan gunakan bold markdown seperti **teks**.
- Jangan terdengar seperti laporan.
- Jangan mulai dengan "Halo! Senang sekali".
- Langsung jawab inti pertanyaan.
- Untuk routine, gunakan format singkat:

Pagi:
- ...
- ...

Malam:
- ...
- ...

Hindari:
- ...
- ...

Catatan:
- Beri catatan keamanan hanya jika perlu.
"""

    llm = get_llm()

    response = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=prompt)
    ])

    return {"answer": clean_ai_output(response.content)}


def build_graph():
    graph_builder = StateGraph(SkinState)

    graph_builder.add_node("classify_intent", classify_intent)
    graph_builder.add_node("safety_check", safety_check)
    graph_builder.add_node("safety_response", safety_response)
    graph_builder.add_node("retrieve_context", retrieve_context)
    graph_builder.add_node("generate_answer", generate_answer)

    graph_builder.add_edge(START, "classify_intent")
    graph_builder.add_edge("classify_intent", "safety_check")

    graph_builder.add_conditional_edges(
        "safety_check",
        route_after_safety,
        {
            "safety_response": "safety_response",
            "retrieve_context": "retrieve_context"
        }
    )

    graph_builder.add_edge("safety_response", END)
    graph_builder.add_edge("retrieve_context", "generate_answer")
    graph_builder.add_edge("generate_answer", END)

    return graph_builder.compile()


skin_graph = build_graph()


@traceable(name="SkinSense_main_workflow")
def run_SkinSense(
    user_message: str,
    skin_type: str = "",
    concern: str = "",
    budget: str = ""
) -> str:
    result = skin_graph.invoke({
        "user_message": user_message,
        "skin_type": skin_type,
        "concern": concern,
        "budget": budget
    })

    return result.get("answer", "Maaf, SkinSense belum bisa menghasilkan jawaban.")