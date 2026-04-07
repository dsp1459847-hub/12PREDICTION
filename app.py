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
    st.error("लाइब्रेरी लोड हो रही है... कृपया 30 सेकंड बाद पेज रिफ्रेश करें।")

# --- एनालिसिस इंजन (Error Handling Fix) ---
def get_deep_predictions(nums, days=11):
    if len(nums) < 15:
        return ["Data Kam"] * days, ["Data Kam"] * days, ["Data Kam"] * days
    
    ai_preds, freq_preds, markov_preds = [], [], []
    current_nums = list(nums)
    
    for d in range(days):
        # 🤖 AI Logic (Pattern Recognition)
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
        
        # 📈 Frequency Logic
        counts = Counter(current_nums[-40:])
        freq_preds.append(f"{counts.most_common(1)[0][0]:02d}")
        
        # 🔗 Markov Logic
        last = current_nums[-1]
        trans = [current_nums[i+1] for i in range(len(current_nums)-1) if current_nums[i] == last]
        markov_preds.append(f"{Counter(trans).most_common(1)[0][0]:02d}" if trans else "--")
        
        # Update for next day prediction
        next_val = ai_preds[-1]
        current_nums.append(int(next_val) if next_val.isdigit() else current_nums[-1])

    return ai_preds, freq_preds, markov_preds

# --- UI Setup ---
st.set_page_config(page_title="MAYA AI Pro", layout="wide")
st.markdown("<h1 style='text-align: center;'>🎯 MAYA AI: Final No-Error Engine</h1>", unsafe_allow_html=True)

uploaded_file = st.file_uploader("📂 अपनी Excel फ़ाइल अपलोड करें", type=['xlsx'], key="v13_fix")

if uploaded_file:
    try:
        df = pd.read_excel(io.BytesIO(uploaded_file.getvalue()), engine='openpyxl')
        df.columns = [str(c).strip().upper() for c in df.columns]
        
        # कॉलम पहचानना (B=Date, C to I=Shifts)
        date_col = df.columns[1]
        shift_cols = list(df.columns[2:9])

        target_date = st.date_input("📅 प्रेडिक्शन शुरू करने की तारीख:", datetime.date.today())

        if st.button("🚀 विश्लेषण शुरू करें"):
            # तारीख को साफ़ करना
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce').dt.date
            
            for day_off in range(11):
                curr_date = target_date + datetime.timedelta(days=day_off)
                st.write(f"---")
                st.subheader(f"📅 प्रेडिक्शन शीट: {curr_date.strftime('%d-%b-%Y')}")
                
                res_list = []
                hist_df = df[df[date_col] < target_date] # हमेशा मूल टारगेट डेट से पहले का डेटा लें
                today_df = df[df[date_col] == curr_date]

                for s in shift_cols:
                    # 💡 खास सुधार: 'XX' या अन्य टेक्स्ट को इग्नोर करना
                    raw_nums = hist_df[s].dropna().astype(str).str.strip()
                    clean = []
                    for n in raw_nums:
                        try:
                            # केवल शुद्ध नंबर्स को ही लिस्ट में डालें
                            num_val = int(float(n))
                            clean.append(num_val)
                        except ValueError:
                            continue # 'XX' मिलने पर उसे छोड़ दें
                    
                    # Same Day Result
                    actual = "--"
                    if not today_df.empty:
                        val = str(today_df[s].values[0]).strip()
                        try:
                            actual = f"{int(float(val)):02d}"
                        except:
                            actual = "--"
                    
                    ai, fr, mk = get_deep_predictions(clean)
                    
                    res_list.append({
                        "Shift": s, 
                        "📍 SAME DAY": actual, 
                        "🤖 AI": ai[day_off], 
                        "📈 FREQ": fr[day_off], 
                        "🔗 MARKOV": mk[day_off]
                    })
                
                st.table(pd.DataFrame(res_list))
            st.balloons()
            
    except Exception as e:
        st.error(f"Error: {e}")
else:
    st.info("एक्सेल फ़ाइल अपलोड करें। अब आपकी शीट में 'XX' होने पर भी एरर नहीं आएगा।")
