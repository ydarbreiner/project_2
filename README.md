## Meteorite Landings Portfolio

I built this Streamlit app to serve as both my professional bio and a data storytelling piece. It walks visitors through who I am, showcases exploratory visuals, and ships a dashboard that lets anyone interact with The Meteoritical Society’s meteorite landings dataset.

### Contact
- **Name:** Brady Reiner  
- **LinkedIn:** [linkedin.com/in/bradyreiner](https://www.linkedin.com/in/bradyreiner)  
- **Email:** brady.reiner@example.com

### App Navigation
1. **Home (`main.py`)** – Landing hero, data source KPIs, refresh instructions, and ethics note.  
2. **Bio (`pages/1_Bio.py`)** – Professional summary, highlights, visualization philosophy, and editable contact template.  
3. **Dashboard (`pages/2_Dashboard.py`)** – Filters, KPIs, linked visuals (timeline + aggregated map + scatter), dataset refresh instructions, and ethics note.  
4. **EDA Gallery (`pages/3_EDA_Gallery.py`)** – Four chart types with “how to read” guides, filters (year/fall type/hemisphere), and download button.  
5. **Future Work (`pages/4_Future_Work.py`)** – Enhancement ideas and reflections from the paper prototype.

### Dataset Information
- **Dataset:** [Meteorite Landings (Kaggle / NASA)](https://www.kaggle.com/datasets/nasa/meteorite-landings)  
- **Row count:** 45,716 meteorites (rows) with lat/long, mass, class, and fall/found labels in the bundled CSV.  
- **Preprocessing:** Columns renamed for Python friendliness, `mass (g)` converted to kilograms/log scale, `year` parsed to integer decades, hemisphere labels derived from latitude, and classification families extracted from `recclass`.  
- **Usage:** Place the CSV as `data/Meteorite_Landings.csv`. `lib/data_utils.py` auto rebuilds derived columns via `st.cache_data`.

**Ethics Note:** Meteorite coordinates reflect discovery reports that may center on colonial exploration routes and well-funded expeditions. Undersampled communities and regions can appear empty despite genuine activity, so treat the visuals as descriptive of cataloged data—not definitive coverage of Earth’s meteorite impacts.

### Requirements
Python 3.9+ and the packages in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### Running the App
```bash
streamlit run main.py
```
`main.py` serves as the landing page (hero, KPIs, ethics note) before visitors jump to Bio, Dashboard, and the rest of the multipage experience.

### Exporting Part 1
1. Review `Part1_Data_Questioning.md`, adjust wording if you swap datasets, and save edits.
2. Use your preferred Markdown-to-PDF tool (e.g., VS Code “Markdown PDF” or `pandoc Part1_Data_Questioning.md -o Part1.pdf`) to create the Part 1 submission.
3. Upload the generated PDF alongside the Streamlit and GitHub links.

### Quick Validation
- `streamlit run main.py` – launches the multipage app locally.  
- (Optional) `python -m pip install -r requirements.txt` before running to ensure dependencies match grading environment.

### AI Assistance
ChatGPT was used for ideation and planning
