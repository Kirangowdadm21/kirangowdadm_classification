import streamlit as st
import json
from datetime import datetime
from classifier import classify_po

st.set_page_config(page_title="PO Category Classifier", layout="wide")

st.markdown(
    """
    <style>
      .app-shell { max-width: 1200px; margin: 0 auto; }
      .hero { padding: 12px 0 6px 0; }
      .hero h1 { font-size: 2.1rem; margin-bottom: 0.2rem; }
      .hero p { color: #6b7280; margin-top: 0; }
      .card { background: #ffffff; border: 1px solid #e5e7eb; border-radius: 14px; padding: 18px; }
      .soft { background: #f9fafb; }
      .label { font-size: 0.85rem; color: #6b7280; text-transform: uppercase; letter-spacing: 0.05em; }
      .pill { display: inline-block; padding: 4px 10px; border-radius: 999px; background: #eef2ff; color: #3730a3; font-weight: 600; }
      .divider { border-top: 1px solid #e5e7eb; margin: 12px 0; }
      .history-item { border-left: 3px solid #111827; padding-left: 10px; margin-bottom: 10px; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.markdown("### Model Overview")
    st.write("PO classifier predicts L1/L2/L3 categories from description + supplier context.")
    st.markdown("### Tips")
    st.write("- Include item type and material")
    st.write("- Mention service vs goods")
    st.write("- Add supplier if known")
    st.markdown("### Settings")
    show_history = st.toggle("Show history panel", value=True)
    history_limit = st.slider("History size", 5, 20, 8)

st.markdown('<div class="app-shell">', unsafe_allow_html=True)
st.markdown(
    """
    <div class="hero">
      <h1>PO L1-L2-L3 Classifier</h1>
      <p>Fast, structured classification for procurement descriptions.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

metrics = st.columns(4)
with metrics[0]:
    st.metric("Total Runs", len(st.session_state.history))
with metrics[1]:
    last_supplier = st.session_state.history[0]["supplier"] if st.session_state.history else "—"
    st.metric("Last Supplier", last_supplier or "—")
with metrics[2]:
    last_time = st.session_state.history[0]["timestamp"] if st.session_state.history else "—"
    st.metric("Last Run", last_time)
with metrics[3]:
    st.metric("Status", "Ready")

left, right = st.columns([3, 2], gap="large")

with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("**Input Details**")
    po_description = st.text_area("PO Description", height=160, placeholder="Example: Stainless steel fasteners for line maintenance")
    supplier = st.text_input("Supplier (optional)", placeholder="Example: Acme Industrial Supply")
    run_col, reset_col = st.columns(2)
    run = run_col.button("Classify", use_container_width=True)
    reset = reset_col.button("Clear", use_container_width=True)
    if reset:
        st.session_state.history = []
        st.experimental_rerun()
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="card soft">', unsafe_allow_html=True)
    st.markdown("**Result**")
    if run:
        if not po_description.strip():
            st.warning("Please enter a PO Description")
        else:
            with st.spinner("Classifying..."):
                result = classify_po(po_description, supplier)
            try:
                parsed = json.loads(result)
                st.json(parsed)
                st.session_state.history.insert(
                    0,
                    {
                        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "supplier": supplier.strip(),
                        "description": po_description.strip(),
                        "result": parsed,
                    },
                )
                st.session_state.history = st.session_state.history[:history_limit]
            except Exception:
                st.error("Invalid model response")
                st.text(result)
    else:
        st.write("Run a classification to see structured categories.")
    st.markdown("</div>", unsafe_allow_html=True)

if show_history:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown("**Recent Classifications**")
    if not st.session_state.history:
        st.write("No runs yet.")
    else:
        for item in st.session_state.history[:history_limit]:
            st.markdown(
                f"""
                <div class="history-item">
                  <div class="label">{item["timestamp"]}</div>
                  <div><span class="pill">{item["supplier"] or "Unknown Supplier"}</span></div>
                  <div>{item["description"]}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

st.markdown("</div>", unsafe_allow_html=True)
