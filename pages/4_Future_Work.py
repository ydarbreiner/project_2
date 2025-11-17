from __future__ import annotations

import streamlit as st


def main():
    st.title("Future Work & Reflection")
    st.caption("Next-stage roadmap and a quick comparison to the Lab 4.3 paper prototype")

    st.subheader("Future Enhancements")
    st.markdown(
        """
        1. Build a meteorite “watch list” that pulls live NASA Fireball data and flags regions that need expedition follow-up.
        2. Add a classification drill-down page that pairs mass distributions with spectrographic imagery for each recclass.
        3. Layer in a comparison slider for two filters (e.g., Northern vs. Southern Hemisphere) so interviewers can instantly contrast KPIs.
        4. Introduce an accessibility checklist panel that surfaces contrast warnings and screen-reader tips for each chart.
        5. Export a curated PDF report (Streamlit `st.download_button`) summarizing the current dashboard slice for recruiters or researchers.
        """
    )

    st.subheader("Prototype vs. Final Build")
    st.markdown(
        """
        Started with a dashboard for drone analytics but I didnt have the data to back it up, so I pivoted to meteorite landings since NASA has a rich open dataset. The Lab 4.3 paper prototype focused on static sketches of potential charts and user flows, while the final Streamlit build is fully interactive with real-time filtering and dynamic visualizations.
        """
    )


if __name__ == "__main__":
    main()
