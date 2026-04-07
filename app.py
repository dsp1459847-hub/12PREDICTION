import streamlit as st
import pandas as pd
import numpy as np
import datetime
import io
from collections import Counter

# sklearn को सुरक्षित तरीके से इम्पोर्ट करना
try:
    from sklearn.ensemble import RandomForestClassifier
except ImportError:
    st.error("संबंधित लाइब्रेरीज़ अभी लोड हो रही हैं... कृपया 1 मिनट बाद पेज रिफ्रेश करें।")

# --- एनालिसिस इंजन ---
def get_deep_predictions(nums, days=11):
    if len(nums) < 20:
        return ["Data Kam"] * days, ["Data Kam"] * days, ["Data Kam"] * days
    
    ai_preds, freq_preds, markov_preds = [], [], []
    current_nums = list(nums)
    
    for d in range(days):
        # AI Logic
        try:
            lookback = 5
            X, y = [], []
            pool = current_nums[-100:] if len(current_nums) > 100 else current_nums
            for i in range(lookback, len(pool)):
                X.append(pool[i-lookback:i])
                y.append(pool[i])
            
            rf = RandomForestClassifier(n_estimators=100, random_state=d)
            rf.fit(X, y)
            last_feat = np.array(current_nums[-lookback:]).reshape(1, -1)
            pred = int(rf.predict(last_feat)[0])
            ai_preds.append(f"{pred:02d}")
        except:
            ai_preds.append("--")
        
        # Frequency Logic
        counts = Counter(current_nums[-40:])
        freq_preds.append(f"{counts.most_common(1)[0][0]:02d}")
        
        # Markov Logic
        last = current_nums[-1]
        trans = [current_nums[i+1] for i in range(len(current_nums)-1) if current_nums[i] == last]
        markov_preds.append(f"{Counter(trans).most_common(1)[0][0]:02d}" if trans else "--")
        
        # Update for next day
        current_nums.append(int(ai_preds[-1]) if ai_preds[-1].isdigit() else current_nums[-1])

    return ai_preds, freq_preds, markov_preds

# --- UI Setup ---
st.set_page_config(page_title="MAYA AI Pro", layout="wide")
st.markdown("<h1 style='text-align: center;'>🎯 MAYA AI: High-Accuracy 10-Day Sheets</h1>", unsafe_allow_html=True)

uploaded_file = st.file_uploader("📂 Excel अपलोड करें", type=['xlsx'], key="v12_fix")

if uploaded_file:
    try:
        df = pd.read_excel(io.BytesIO(uploaded_file.getvalue()), engine='openpyxl')
        df.columns = [str(c).strip().upper() for c in df.columns]
        date_col, shift_cols = df.columns[1], list(df.columns[2:9])

        target_date = st.date_input("📅 तारीख चुनें:", datetime.date.today())

        if st.button("🚀 विश्लेषण शुरू करें"):
            df[date_col] = pd.to_datetime(df[date_col]).dt.date
            
            for day_off in range(11):
                curr_date = target_date + datetime.timedelta(days=day_off)
                st.write(f"---")
                st.subheader(f"📅 प्रेडिक्शन शीट: {curr_date.strftime('%d-%b-%Y')}")
                
                res = []
                hist_df = df[df[date_col] < target_date]
                today_df = df[df[date_col] == curr_date]

                for s in shift_cols:
                    s_nums = hist_df[s].dropna().astype(str).str.strip()
                    clean = [int(float(n)) for n in s_nums if n.replace('.0','').isdigit()]
                    
                    actual = f"{int(float(today_df[s].values[0])):02d}" if not today_df[s].dropna().empty else "--"
                    ai, fr, mk = get_deep_predictions(clean)
                    
                    res.append({"Shift": s, "📍 SAME DAY": actual, "🤖 AI": ai[day_off], "📈 FREQ": fr[day_off], "🔗 MARKOV": mk[day_off]})
                
                st.table(pd.DataFrame(res))
            st.balloons()
    except Exception as e:
        st.error(f"Error: {e}")
        
