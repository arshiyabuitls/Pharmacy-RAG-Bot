
import streamlit as st
from datetime import date

from chatbot import ask_pharmacy_bot
from prescription_checker import check_prescription
from medicine_manager import check_medicine
from rag import add_pdf_to_knowledge_base


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Pharmacy Safety Assistant",
    page_icon="💊",
    layout="centered"
)


# ==========================================
# HEADER
# ==========================================

st.title("Pharmacy Safety Assistant")

st.caption(
    "Prescription Handling, Storage and Safety Explainer"
)

st.info(
    "This assistant provides preliminary pharmacy information. "
    "It does not replace a qualified pharmacist or prescriber."
)


# ==========================================
# SIDEBAR
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("About This Assistant")

    st.write("Available features:")
    st.write("1. Prescription Completeness Checker")
    st.write("2. Medicine Storage and Expiry Checker")
    st.write("3. Pharmacy Knowledge Assistant")
    st.write("4. Pharmacy Reference PDF Upload")

    st.warning(
        "Do not enter real patient-identifying information. "
        "Automated checks do not establish that a medicine is safe to use."
    )

    if st.button("Clear Chat Conversation"):
        st.session_state.messages = []
        st.rerun()


# ==========================================
# FEATURE 1: PRESCRIPTION COMPLETENESS CHECKER
# ==========================================

st.header("1. Prescription Completeness Checker")

st.write(
    "Check whether expected prescription field labels are present "
    "in the text you provide."
)

prescription_text = st.text_area(
    "Paste prescription text",
    placeholder=(
        "Patient name: Example Patient\n"
        "Medicine name: Example Medicine\n"
        "Strength: Example strength\n"
        "Instructions: As prescribed\n"
        "Prescriber: Example prescriber\n"
        "Prescription date: YYYY-MM-DD"
    ),
    height=180,
    key="prescription_input"
)

if st.button("Check Prescription", key="check_prescription_button"):
    if not prescription_text.strip():
        st.warning("Please enter prescription text first.")
    else:
        try:
            result = check_prescription(prescription_text)

            st.subheader("Prescription Check Result")
            st.write("**Status:**", result["status"])

            if result["missing_fields"]:
                st.warning("Field labels not detected:")
                for field in result["missing_fields"]:
                    st.write(f"- {field}")
            else:
                st.success(
                    "All configured field labels were detected."
                )

            st.info(
                "This is a text-pattern check only. It does not validate "
                "dosages, prescription legality, or clinical appropriateness. "
                "A qualified professional must verify the prescription."
            )

        except Exception as error:
            st.error(f"Prescription check failed: {error}")


# ==========================================
# FEATURE 2: MEDICINE STORAGE AND EXPIRY
# ==========================================

st.divider()
st.header("2. Medicine Storage and Expiry Checker")

st.write(
    "Compare the medicine's recorded expiry date and storage temperature "
    "against the limits specified for the actual product."
)

with st.form("medicine_check_form"):
    expiry_date = st.date_input(
        "Medicine expiry date",
        value=date.today(),
        key="medicine_expiry_date"
    )

    storage_temp = st.number_input(
        "Recorded storage temperature (°C)",
        value=5.0,
        step=0.5,
        key="medicine_storage_temp"
    )

    min_temp = st.number_input(
        "Minimum permitted temperature (°C)",
        value=2.0,
        step=0.5,
        key="medicine_min_temp"
    )

    max_temp = st.number_input(
        "Maximum permitted temperature (°C)",
        value=8.0,
        step=0.5,
        key="medicine_max_temp"
    )

    submitted = st.form_submit_button(
        "Check Storage and Expiry"
    )

if submitted:
    try:
        warnings = check_medicine(
            expiry_date=expiry_date,
            storage_temp=storage_temp,
            min_temp=min_temp,
            max_temp=max_temp
        )

        st.subheader("Storage and Expiry Results")

        for warning in warnings:
            warning = str(warning)

            if warning.startswith(("EXPIRED", "INVALID")):
                st.error(warning)
            elif warning.startswith(
                ("EXPIRY WARNING", "STORAGE WARNING")
            ):
                st.warning(warning)
            else:
                st.info(warning)

    except Exception as error:
        st.error(f"Storage and expiry check failed: {error}")

st.caption(
    "If a medicine is expired or has experienced a temperature excursion, "
    "consult a qualified pharmacist or the manufacturer before deciding "
    "whether it can be used."
)


# ==========================================
# FEATURE 3: PHARMACY REFERENCE PDF UPLOAD
# ==========================================

st.divider()
st.header("3. Add Pharmacy Reference PDF")

st.write(
    "Upload a text-based pharmacy PDF to add its contents to "
    "the chatbot's local knowledge base."
)

uploaded_pdf = st.file_uploader(
    "Choose a pharmacy reference PDF",
    type=["pdf"],
    key="pharmacy_pdf_upload"
)

if st.button("Add PDF to Knowledge Base"):
    if uploaded_pdf is None:
        st.warning("Please select a PDF file first.")

    else:
        pdf_bytes = uploaded_pdf.getvalue()

        if len(pdf_bytes) > 10 * 1024 * 1024:
            st.error("Please upload a PDF smaller than 10 MB.")

        elif not pdf_bytes.startswith(b"%PDF-"):
            st.error("The selected file does not appear to be a valid PDF.")

        else:
            with st.spinner("Processing PDF and updating the knowledge base..."):
                try:
                    chunk_count = add_pdf_to_knowledge_base(
                        pdf_bytes,
                        uploaded_pdf.name
                    )

                    st.success(
                        f"PDF added successfully. "
                        f"Processed {chunk_count} text chunks."
                    )

                    st.info(
                        "You can now ask questions about this document "
                        "in the Pharmacy Knowledge Assistant below."
                    )

                except Exception as error:
                    st.error(f"Could not process PDF: {error}")


# ==========================================
# FEATURE 4: PHARMACY KNOWLEDGE ASSISTANT
# ==========================================

st.divider()
st.header("4. Pharmacy Knowledge Assistant")

st.write(
    "Ask questions about prescription handling, medicine storage, "
    "expiry guidelines, and pharmacist responsibilities."
)


# DISPLAY CHAT HISTORY

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# CHAT INPUT AND RESPONSE

question = st.chat_input("Ask a pharmacy question...")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner(
            "Searching pharmacy documents and preparing an answer..."
        ):
            try:
                result = ask_pharmacy_bot(question)
                answer = result["answer"]

            except Exception as error:
                answer = (
                    "Could not generate an answer. Check that Ollama is "
                    "running and the knowledge base is available.\n\n"
                    f"Error details: {error}"
                )

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Educational support only. A qualified pharmacist or prescriber "
    "must make clinical decisions."
)