import streamlit as st

st.set_page_config(page_title="For You", page_icon="💐", layout="centered")

st.markdown("""
<style>
.stApp {background:#0c0a0e;}
header, footer {visibility:hidden;}
.block-container {padding-top:1rem; max-width:520px;}
.st-key-open {position:fixed; bottom:24px; left:50%; transform:translateX(-50%);
              z-index:999; width:max-content;}
.st-key-open button {background:#c2185b; color:#fff; border:0; border-radius:30px;
              padding:.7rem 1.5rem; animation:pulse 1.6s infinite;}
@keyframes pulse {50% {transform:scale(1.07); box-shadow:0 0 22px #ff5c9d;}}
.card {background:#fff6f0; color:#4a1228; border-radius:14px; padding:28px 18px;
       text-align:center; font-family:Georgia,serif; line-height:1.9;
       border:2px solid #e8b4bc; animation:rise .9s ease-out;}
.card p {color:#4a1228;}
@keyframes rise {from {opacity:0; transform:translateY(30px);}}
</style>
""", unsafe_allow_html=True)


@st.dialog("💌")
def card():
    st.markdown("""
<div class="card">
<h3 style="color:#a3134f">Thank you for accepting my heart</h3>
<p>I gave it to you, unsure and bare,<br>
and you held it like it belonged there.<br>
These flowers are only words and light,<br>
they will not fade, not overnight,<br>
and neither will the way I feel,<br>
quiet, certain, soft and real.</p>
<p><i>Adeyemi loves you dearly.</i> ❤️</p>
</div>
""", unsafe_allow_html=True)


st.image("bouquet.png", width="stretch")
if st.button("💌 Tap to see card", key="open"):
    card()
