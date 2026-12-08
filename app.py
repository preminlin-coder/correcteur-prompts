import json
import streamlit as st
from openai import OpenAI

client = OpenAI(api_key=st.secrets["API_KEY"], base_url=st.secrets["API_URL"])
MODELE = st.secrets["MODELE"]

SYSTEM = """Tu es un correcteur de prompts. Analyse le prompt de l'utilisateur.
Détecte : ton trop violent ou agressif, formulations ambiguës, manque de clarté.
Réponds UNIQUEMENT en JSON, sans aucun texte autour :
{"problemes":[{"extrait":"","type":"violence|ambiguite|clarte|autre",
"explication":"","alternatives":["","",""]}],
"version_corrigee":""}
Si tout est bon, renvoie "problemes": []. Garde la langue et le sens d'origine."""

st.title("Correcteur de prompts")

# Mot de passe pour protéger vos crédits
if st.text_input("Mot de passe", type="password") != st.secrets["MOT_DE_PASSE"]:
    st.stop()

prompt = st.text_area("Votre prompt", height=150)

if st.button("Analyser") and prompt.strip():
    try:
        r = client.chat.completions.create(
            model=MODELE,
            temperature=0.2,
            messages=[{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": prompt}],
        )
    except Exception as e:
        st.error(f"Erreur de l'API : {e}")
        st.stop()

    txt = r.choices[0].message.content.strip()
    txt = txt.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        d = json.loads(txt)
    except Exception:
        st.error("Réponse illisible, réessayez.")
        st.code(txt)
        st.stop()

    if not d.get("problemes"):
        st.success("Aucun problème détecté.")
    for p in d.get("problemes", []):
        st.warning(f"« {p.get('extrait','')} » ({p.get('type','')}) : {p.get('explication','')}")
        for a in p.get("alternatives", []):
            st.write("→", a)
    st.subheader("Version corrigée")
    st.write(d.get("version_corrigee", ""))
