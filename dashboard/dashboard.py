import streamlit as st
import requests
import matplotlib.pyplot as plt

st.set_page_config(page_title="AI Test Result Analyzer", layout="wide")
BACKEND = "http://127.0.0.1:5000"

st.title("📡 AI-Based Test Result Analyzer")
st.caption("Enterprise Telecom AI Diagnostics Platform")

# ---------------------------
# MAIN TABS
# ---------------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Test Analytics Dashboard",
    "🔌 Remote Device Access",
    "🧩 Multi MTS5800"
])

# =====================================================
# TAB 1 — AI TEST DASHBOARD
# =====================================================
with tab1:

    st.subheader("📤 Upload New Test Report")
    uploaded = st.file_uploader("Upload PDF / CSV / JSON / TXT", type=["pdf","csv","json","txt"])

    if uploaded:
        with st.spinner("Analyzing test report..."):
            files = {"file": uploaded}
            res = requests.post(f"{BACKEND}/upload", files=files).json()

        st.success("Test analysis completed successfully!")
        st.write("Status:", res["status"])
        st.write("Fault Type:", res["fault_type"])
        st.write("Recommendation:", res["recommendation"])
        st.divider()

    st.subheader("📂 Test History & Detailed Reports")
    data = requests.get(f"{BACKEND}/reports").json()

    if not data:
        st.info("No test reports uploaded yet.")
    else:
        for r in data:
            with st.expander(f"📄 {r['filename']} | {r['status']} | {r['created_at']}"):

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("### 🧪 Test Summary")
                    st.write("Status:", r["status"])
                    st.write("Fault:", r["fault_type"])
                    st.write("Recommendation:", r["recommendation"])

                    if r.get("extra_data"):
                        st.markdown("### 🔍 Detailed Fields")
                        for k, v in r["extra_data"].items():
                            st.write(f"{k}: {v}")

                    st.markdown(f"📄 [Download PDF]({BACKEND}/download/{r['_id']})")

                with col2:
                    faults = {}
                    for f in r["fault_type"].split(","):
                        faults[f.strip()] = faults.get(f.strip(), 0) + 1

                    if faults:
                        fig = plt.figure()
                        plt.bar(faults.keys(), faults.values())
                        plt.title("Fault Distribution")
                        st.pyplot(fig)

    st.divider()
    st.subheader("📈 Overall Analytics")
    stats = requests.get(f"{BACKEND}/stats").json()

    c1, c2 = st.columns(2)
    with c1:
        fig1 = plt.figure()
        plt.bar(stats["status"].keys(), stats["status"].values())
        plt.title("Pass / Fail Overview")
        st.pyplot(fig1)

    with c2:
        fig2 = plt.figure()
        plt.bar(stats["faults"].keys(), stats["faults"].values())
        plt.title("Fault Overview")
        plt.xticks(rotation=30)
        st.pyplot(fig2)

    st.markdown("### 📊 Power BI Integration")
    st.code("Use this URL in Power BI → Get Data → Web → http://127.0.0.1:5000/powerbi/data")

# =====================================================
# TAB 2 — 🔌 SINGLE DEVICE
# =====================================================
with tab2:

    st.subheader("🔐 Viavi MTS-5800 Test Control Center")

    ip = st.text_input("Device IP Address")
    port = st.selectbox("SCPI Port", ["8000", "8001", "8002"], index=2)

    tests = requests.get(f"{BACKEND}/scpi/tests").json()

    st.divider()
    st.markdown("## 🧪 Automated Test Library")

    category = st.selectbox("Test Category", list(tests.keys()))
    test = st.selectbox("Select Test", list(tests[category].keys()))

    st.info("⏳ Each test enforces a minimum 2 minute execution window")

    if st.button("▶ START SELECTED TEST", use_container_width=True):

        with st.spinner("Executing SCPI workflow..."):
            res = requests.post(
                f"{BACKEND}/scpi/run_test",
                json={
                    "ip": ip,
                    "port": port,
                    "category": category,
                    "test": test
                }
            ).json()

        if "log" in res:
            st.success("Test executed successfully")
            st.text_area("Execution Log", res["log"], height=400)
        else:
            st.error(res["error"])

# =====================================================
# TAB 3 — 🧩 MULTI MTS5800
# =====================================================
with tab3:

    st.subheader("🧩 Dual MTS-5800 Parallel Test System")

    c1, c2 = st.columns(2)

    with c1:
        ip1 = st.text_input("Device-1 IP Address", key="ip1")

    with c2:
        ip2 = st.text_input("Device-2 IP Address", key="ip2")

    port = st.selectbox("SCPI Port", ["8000", "8001", "8002"], index=2, key="multi_port")

    tests = requests.get(f"{BACKEND}/scpi/tests").json()

    st.divider()
    st.markdown("## 🧪 Synchronized Test Library")

    category = st.selectbox("Test Category", list(tests.keys()), key="multi_cat")
    test = st.selectbox("Select Test", list(tests[category].keys()), key="multi_test")

    st.warning("⚠ Both devices will execute the same workflow simultaneously")
    st.info("⏳ Each workflow enforces a minimum 2 minute execution window")

    if st.button("🚀 START DUAL DEVICE TEST", use_container_width=True):

        if not ip1 or not ip2:
            st.error("Please enter both device IPs")
        else:
            with st.spinner("Running synchronized workflows on both devices..."):

                res1 = requests.post(f"{BACKEND}/scpi/run_test", json={
                    "ip": ip1, "port": port, "category": category, "test": test
                }).json()

                res2 = requests.post(f"{BACKEND}/scpi/run_test", json={
                    "ip": ip2, "port": port, "category": category, "test": test
                }).json()

            st.success("Dual-device test completed")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 📟 Device-1 Log")
                if "log" in res1:
                    st.text_area("MTS-5800-A", res1["log"], height=400)
                else:
                    st.error(res1["error"])

            with col2:
                st.markdown("### 📟 Device-2 Log")
                if "log" in res2:
                    st.text_area("MTS-5800-B", res2["log"], height=400)
                else:
                    st.error(res2["error"])
