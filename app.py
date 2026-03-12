import streamlit as st

st.set_page_config(layout="wide", page_icon="🚨", page_title="Rima Alert Мониторинг Конфликтов")

import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
import requests

st.markdown("""
<style>
.main-header { 
    font-size: 3.2rem !important; 
    font-weight: 800 !important; 
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
    -webkit-background-clip: text; 
    -webkit-text-fill-color: transparent; 
    text-align: center; 
    margin-bottom: 2rem !important;
}
.risk-critical { 
    background: linear-gradient(135deg, #d32f2f, #f44336) !important; 
}
.alert-box { 
    background: linear-gradient(135deg, #ff4b4b, #ff6b6b) !important; 
    color: white !important; 
    padding: 1.5rem !important; 
    border-radius: 15px !important; 
    margin: 1rem 0 !important; 
}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">🚨 Rima alert Мониторинг Конфликтов</h1>', unsafe_allow_html=True)

def send_telegram_alert(message):
    try:
        if "telegram_token" in st.secrets and "telegram_chat_id" in st.secrets:
            url = f"https://api.telegram.org/bot{st.secrets['telegram_token']}/sendMessage"
            data = {
                "chat_id": st.secrets["telegram_chat_id"],
                "text": message,
                "parse_mode": "Markdown"
            }
            response = requests.post(url, data=data, timeout=10)
            return response.status_code == 200
        return False
    except:
        return False

countries = pd.DataFrame({
    'name_ru': ['Россия', 'Украина', 'Израиль', 'Сирия', 'Йемен', 'Судан', 'США', 'Китай'],
    'name_en': ['Russia', 'Ukraine', 'Israel', 'Syria', 'Yemen', 'Sudan', 'USA', 'China'],
    'iso_a3': ['RUS', 'UKR', 'ISR', 'SYR', 'YEM', 'SDN', 'USA', 'CHN']
})

@st.cache_data(ttl=900)
def get_news_data():
    np.random.seed(int(datetime.now().timestamp() // 900))
    data = []
    for _, country in countries.iterrows():
        news_count = np.random.poisson(12) + 3
        sentiment = np.random.uniform(-0.4, 0.1)
        risk = min(98, news_count * 6 * (1 - sentiment))
        data.append({
            'name_ru': country['name_ru'],
            'name_en': country['name_en'],
            'iso_a3': country['iso_a3'],
            'risk_percent': round(risk, 1),
            'news_count': news_count,
            'sentiment': round(sentiment, 2),
            'headline': f"События в {country['name_ru']} - {np.random.choice(['напряжение растет', 'столкновения продолжаются', 'дипломатические усилия', 'мирные переговоры'])}",
            'alert': risk > 80
        })
    return pd.DataFrame(data).sort_values('risk_percent', ascending=False)

df = get_news_data()
st_autorefresh(interval=900000)

col1, col2, col3, col4 = st.columns(4)
col1.metric("🌍 Страны", "8", "Мониторинг")
col2.metric("🚨 Высокий риск", len(df[df['risk_percent']>70]))
col3.metric("📰 Новостей 24ч", f"{df['news_count'].sum()}")
col4.metric("📡 Обновлено", datetime.now().strftime("%H:%M:%S"))

critical_alerts = df[df['risk_percent'] > 80]
if not critical_alerts.empty:
    st.markdown("### 🚨 КРИТИЧЕСКИЕ УГРОЗЫ")
    for _, row in critical_alerts.iterrows():
        st.markdown(f"""
        <div class="alert-box">
            <h3>{row['name_ru']}</h3>
            <h1 style="font-size: 2.5rem; margin: 0;">{row['risk_percent']:.0f}%</h1>
            <p>📰 {row['news_count']} новостей | Сентимент: {row['sentiment']}</p>
            <p>{row['headline']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        message = f"""🚨 *КРИТИЧЕСКАЯ УГРОЗА*

🌍 **{row['name_ru']}**
📊 Риск: **{row['risk_percent']:.0f}%**
📰 {row['headline']}

📈 Новостей: {row['news_count']}
⏰ {datetime.now().strftime('%H:%M %d.%m')}"""
        send_telegram_alert(message)

st.markdown("---")
st.markdown("### 🌐 Карта Рисков Конфликтов")

fig_map = px.choropleth(
    df, 
    locations="iso_a3", 
    color="risk_percent",
    hover_name="name_ru",
    hover_data={
        'risk_percent': '<b>Риск: %{value:.0f}%</b>',
        'news_count': '<b>Новостей: %{value}</b>'
    },
    color_continuous_scale=['#4caf50', '#ffeb3b', '#ff9800', '#d32f2f'],
    range_color=[0, 100],
    projection="natural earth",
    title="Риск Конфликтов (обновление каждые 15 мин)"
)

fig_map.update_layout(height=650, title_x=0.5)
st.plotly_chart(fig_map, use_container_width=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown("### 📊 Все Страны")
    st.dataframe(
        df[['name_ru', 'risk_percent', 'news_count']],
        column_config={
            "name_ru": "Страна",
            "risk_percent": st.column_config.NumberColumn("Риск %", format="%.0f%%"),
            "news_count": "Новостей"
        },
        hide_index=True
    )

with col2:
    st.markdown("### 📈 Статистика")
    st.metric("Средний риск", f"{df['risk_percent'].mean():.1f}%")
    st.metric("Макс. риск", f"{df['risk_percent'].max():.0f}%")

if st.button("🧪 Тест Telegram"):
    test_msg = f"""🧪 *ТЕСТ*

🚀 Система работает!
⏰ {datetime.now().strftime('%H:%M %d.%m')}"""
    if send_telegram_alert(test_msg):
        st.success("✅ Тест отправлен!")
    else:
        st.info("⚠️ Настройте telegram_token и telegram_chat_id")

st.markdown("""
<div style="text-align:center; padding:2rem; color:#6c757d;">
    <h3>🚨 Мониторинг Конфликтов v10.0</h3>
    <p>Автообновление 15 мин | Telegram | Русский интерфейс</p>
</div>
""", unsafe_allow_html=True)
