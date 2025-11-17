from __future__ import annotations

from pathlib import Path

import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"

PROFILE = {
    "name": "Brady Reiner",
    "tagline": "Computer Sceince Student | Nerd | Data Visualization Enthusiast",
    "summary": (
        "Hi, I am 26 years old, I am a computer science student at the MSU Denver. I enjoy all things science related and i enjoy learning more about the world around me. I am passionate about data visualization and how it can be used to communicate complex information in a clear and engaging way."
    ),
    "interests": (
        "In my personal life, I enjoy hiking, reading science fiction novels, and experimenting with new cooking recipes. I am always looking for new ways to challenge myself and grow both personally and professionally."
    ),
}

HIGHLIGHTS = [
    "Machine Learning: Experienced with scikit-learn, TensorFlow, and PyTorch | Data Visualization: Proficient in Matplotlib, Seaborn, Plotly, and Tableau.",
    "Tools: Python, Excel, SQL, Git, Jupyter Notebooks, etc.",
    "Strengths: Data Visualization, Data Cleaning, Statistical Analysis, Problem-Solving, Communication.",
    "Helped create a CV model to improve accuracy of asset detection of electrical utility infrastructure.",
]

CONTACT = {
    "Email": "breiner3@msudenver.edu",
    "LinkedIn": "https://www.linkedin.com/in/bradyreiner"
}
# -----------------------------------------------------------------------------------------------


def render_profile_image():
    image_path = ASSETS_DIR / "bradyr_portrait.jpg"
    if image_path.exists():
        st.image(
            str(image_path),
            caption="Brady Reiner",
            width=260,
        )


def main():
    st.title(f"{PROFILE['name']} — Data Visualization Portfolio")
    st.caption(PROFILE["tagline"])
    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("Professional Summary")
        st.write(PROFILE["summary"])
        st.write(PROFILE["interests"])
    with col2:
        render_profile_image()

    st.subheader("Highlights")
    st.markdown("\n".join(f"- {item}" for item in HIGHLIGHTS))

    st.subheader("Visualization Philosophy")
    st.write(
        """
        Clarity, inclusivity, and transparency guide every design decision. I prefer color-blind-safe palettes, 
        emphasize plain-language annotations, and document data context so that viewers understand both what the 
        data says and the limits of interpretation.
        """
    )

    st.subheader("Contact")
    st.markdown("\n".join(f"- **{label}:** {value}" for label, value in CONTACT.items()))


if __name__ == "__main__":
    main()
