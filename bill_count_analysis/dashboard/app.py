import streamlit as st
from pathlib import Path
import subprocess
import sys

APP = Path(__file__).resolve().parents[2] / "dashboard" / "app.py"
st.warning("The main Midnight Neon dashboard is now in dashboard/app.py")
st.code(f'py -m streamlit run "{APP}"', language="powershell")
