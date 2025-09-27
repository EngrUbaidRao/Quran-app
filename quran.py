import streamlit as st
import requests

# Your Hadith API key
HADITH_API_KEY = "$2y$10$5wsiVIci76OtmBe9x7cEcI6tnl8jyVJwb30wVpwdTGdIbw58yeK"

st.set_page_config("Hidayah App", page_icon="🌙")
st.title("🌙 Hidayah App")

# Tabs
tab1, tab2, tab3 = st.tabs(["Qur'an", "Hadith", "Prayer"])

# ------------------------- QURAN -------------------------
with tab1:
    st.header("📖 Qur'an Section")

    surah_num = st.number_input("Enter Surah Number (1-114)", min_value=1, max_value=114, value=1)
    lang = st.radio("Select Translation", ["en", "ur"], horizontal=True)

    if st.button("Get Surah"):
        try:
            quran_url = f"https://api.alquran.cloud/v1/surah/{surah_num}/{lang}.asad"
            res = requests.get(quran_url)

            if res.status_code == 200:
                data = res.json()["data"]
                st.subheader(data["englishName"])
                for ayah in data["ayahs"]:
                    st.write(f"{ayah['numberInSurah']}. {ayah['text']}")
            else:
                st.error("Failed to fetch Quran data")
        except Exception as e:
            st.error(f"Error: {e}")

# ------------------------- HADITH -------------------------
# ------------------------- HADITH -------------------------
with tab2:
    st.header("📜 Hadith Section")

    search_query = st.text_input("🔍 Search Hadith (English)", "")

    try:
        # First try HadithAPI.com
        books_url = f"https://hadithapi.com/api/books?apiKey={HADITH_API_KEY}"
        res_books = requests.get(books_url)

        if res_books.status_code == 200:
            books_data = res_books.json().get("books", [])
            book_names = [b["bookName"] for b in books_data]

            selected_book = st.selectbox("📚 Select Hadith Book", book_names)

            if selected_book:
                # Find book ID
                book_id = next((b["id"] for b in books_data if b["bookName"] == selected_book), None)

                if book_id:
                    chapters_url = f"https://hadithapi.com/api/book/{book_id}/chapters?apiKey={HADITH_API_KEY}"
                    res_chapters = requests.get(chapters_url)

                    if res_chapters.status_code == 200:
                        chapters = res_chapters.json().get("chapters", [])
                        chapter_names = [c["chapterEnglish"] for c in chapters]
                        selected_chapter = st.selectbox("📖 Select Chapter", chapter_names)

                        if selected_chapter:
                            chapter_id = next((c["id"] for c in chapters if c["chapterEnglish"] == selected_chapter), None)
                            hadiths_url = f"https://hadithapi.com/api/chapter/{chapter_id}/hadiths?apiKey={HADITH_API_KEY}"
                            res_hadiths = requests.get(hadiths_url)

                            if res_hadiths.status_code == 200:
                                hadiths = res_hadiths.json().get("hadiths", [])

                                # Apply search filter
                                if search_query:
                                    hadiths = [h for h in hadiths if search_query.lower() in h["hadithEnglish"].lower()]

                                # Show results
                                for h in hadiths[:10]:
                                    st.write(f"**Hadith {h['hadithNumber']}**")
                                    st.write(h["hadithEnglish"])
                                    st.write("---")
                            else:
                                st.error("Failed to fetch hadiths.")
        else:
            # Fallback simple backup
            st.warning("HadithAPI not working, using backup source (simplified text only).")

            backup_url = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari.json"
            res = requests.get(backup_url)

            if res.status_code == 200:
                hadiths = res.json()
                if search_query:
                    hadiths = [h for h in hadiths if search_query.lower() in h['text'].lower()]
                else:
                    hadiths = hadiths[:5]

                for h in hadiths[:10]:
                    st.write(f"**Hadith {h['hadithnumber']}**: {h['text']}")
            else:
                st.error("Backup Hadith source failed.")
    except Exception as e:
        st.error(f"Error loading Hadith: {e}")

# ------------------------- PRAYER -------------------------
with tab3:
    st.header("🕌 Prayer Times")

    city = st.text_input("Enter City", "Karachi")
    country = st.text_input("Enter Country", "Pakistan")

    if st.button("Get Prayer Times"):
        try:
            prayer_url = f"http://api.aladhan.com/v1/timingsByCity?city={city}&country={country}&method=2"
            res = requests.get(prayer_url)

            if res.status_code == 200:
                timings = res.json()["data"]["timings"]
                st.success(f"Prayer Times for {city}, {country}")
                for prayer, time in timings.items():
                    st.write(f"**{prayer}**: {time}")
            else:
                st.error("Failed to fetch prayer times")
        except Exception as e:
            st.error(f"Error: {e}")
