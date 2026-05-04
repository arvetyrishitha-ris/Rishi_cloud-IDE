import streamlit as st
import traceback
import tempfile
import os
import requests
import base64

# ---------------- CONFIG ----------------
GITHUB_TOKEN = "your_github_token_here"
GITHUB_REPO = "username/repo"   # example: rishi123/cloud-ide

# Simulated cloud storage
STORAGE_DIR = "cloud_storage"
os.makedirs(STORAGE_DIR, exist_ok=True)

# ---------------- CODE EDITOR ----------------
st.title("☁️ Mini Cloud IDE")

filename = st.text_input("Enter filename", "test.py")
code = st.text_area("Write your Python code here:")

# ---------------- AUTO-CORRECTION ----------------
def auto_correct(code):
    # basic fixes
    code = code.replace("pritn", "print")
    code = code.replace("prin(", "print(")
    return code

# ---------------- EXECUTION ENGINE ----------------
def run_code(code):
    try:
        compiled = compile(code, filename, 'exec')
        output = {}

        exec(compiled, {"__builtins__": {}})  # sandbox (limited)

        return "✅ Code executed successfully!", None

    except Exception as e:
        error_msg = traceback.format_exc()
        return None, error_msg

# ---------------- SAVE TO CLOUD ----------------
def save_code(filename, code):
    path = os.path.join(STORAGE_DIR, filename)
    with open(path, "w") as f:
        f.write(code)
    return path

# ---------------- GITHUB UPLOAD ----------------
def upload_to_github(filename, code):
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{filename}"
    content = base64.b64encode(code.encode()).decode()

    data = {
        "message": "Uploaded from Cloud IDE",
        "content": content
    }

    headers = {
        "Authorization": f"token {GITHUB_TOKEN}"
    }

    response = requests.put(url, json=data, headers=headers)
    return response.status_code

# ---------------- BUTTON ACTIONS ----------------
if st.button("▶ Run Code"):

    st.subheader("🔍 Auto-Corrected Code")
    corrected_code = auto_correct(code)
    st.code(corrected_code)

    st.subheader("💾 Saving to Cloud...")
    path = save_code(filename, corrected_code)
    st.success(f"Saved at {path}")

    st.subheader("⚙ Running Code...")
    result, error = run_code(corrected_code)

    if error:
        st.error("❌ Error Found!")
        st.text(error)

        # show error line
        lines = error.split("\n")
        for line in lines:
            if "line" in line:
                st.warning(f"👉 {line}")

    else:
        st.success(result)

    st.subheader("☁ Upload to GitHub")
    status = upload_to_github(filename, corrected_code)

    if status == 201:
        st.success("✅ Uploaded to GitHub!")
    else:
        st.error("❌ GitHub upload failed")
