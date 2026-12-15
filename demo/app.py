# streamlit run demo/app.py
import os, sys, time
import numpy as np
import pandas as pd
import altair as alt
import joblib
import streamlit as st
from scipy import stats

KLASOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(KLASOR)
sys.path.insert(0, os.path.join(KLASOR, "demo"))
import sim_demo_final as sd

st.set_page_config(page_title="Yatak Atama Prototipi", layout="wide")

# görünüm
import base64

@st.cache_data
def gorsel_b64(yol):
    with open(yol, "rb") as f:
        return base64.b64encode(f.read()).decode()

KOYU, BEJ, MAVIGRI, ZEMIN = "#232323", "#BCAB8F", "#CBD3D8", "#F2F1EF"
st.markdown(f"""
<style>
.stApp {{ background: {ZEMIN}; }}
html, body, .stApp, button, input, textarea {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 3.6rem; max-width: 1240px; }}
h1, h2, h3 {{ font-weight: 400 !important; letter-spacing: -0.02em; color: {KOYU}; }}
.marka {{ font-weight: 600; letter-spacing: .08em; font-size: 15px; color: {KOYU}; padding-top: 8px; }}
.marka span {{ display: block; font-weight: 400; color: #777; letter-spacing: 0; font-size: 11px; margin-top: 2px; }}
.st-key-sayfa [data-testid="stButtonGroup"] {{ justify-content: flex-end; gap: 0; background: #fff; padding: 4px; border-radius: 2px; width: fit-content; margin-left: auto; }}
.st-key-sayfa button {{ border: none !important; border-radius: 2px !important; font-size: 12.5px; padding: 4px 10px !important; background: transparent; color: #333; box-shadow: none !important; }}
.st-key-sayfa button[data-testid="stBaseButton-segmented_controlActive"] {{ background: {KOYU} !important; color: #fff !important; }}
.hero {{ position: relative; height: 560px; border-radius: 2px; overflow: hidden; background: #ddd; }}
.hero-foto {{ position: absolute; inset: 0; background-size: cover; background-position: center 40%; z-index: 0; }}
.hero::before {{ content: ""; position: absolute; inset: 0; z-index: 1;
  background: linear-gradient(90deg, rgba(242,241,239,.94) 0%, rgba(242,241,239,.62) 36%, rgba(242,241,239,0) 60%); }}
.hero h1 {{ z-index: 2; position: absolute; left: 36px; top: 44px; margin: 0; font-size: 62px; line-height: 1.03; color: {KOYU}; max-width: 560px; }}
.hero-kart {{ z-index: 2; position: absolute; left: 24px; bottom: 24px; width: 440px; background: #fff; padding: 16px 18px 86px; border-radius: 2px; }}
.hero-kart p {{ margin: 0; font-size: 15px; line-height: 1.5; color: #333; }}
.st-key-giris_butonlar {{ margin-top: -104px; margin-left: 42px; width: 410px; position: relative; z-index: 3; }}
.st-key-cta_sim button, .st-key-cta_tahmin button {{ border: none; border-radius: 2px; font-size: 13px; padding: 6px 14px; width: 100%; }}
.st-key-cta_sim button {{ background: {BEJ}; color: {KOYU}; }}
.st-key-cta_tahmin button {{ background: {KOYU}; color: #fff; }}
.st-key-cta_sim button:hover, .st-key-cta_tahmin button:hover {{ opacity: .85; color: inherit; }}
.bolum {{ margin: 72px 0 24px; }}
.bolum h2 {{ font-size: 36px; line-height: 1.12; margin: 0; }}
.bolum p {{ font-size: 14px; line-height: 1.55; color: #444; margin: 0; max-width: 460px; }}
.ikili {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
.kart {{ min-height: 250px; padding: 16px 18px; border-radius: 2px; display: flex; flex-direction: column; justify-content: space-between; }}
.kart .ust {{ display: flex; justify-content: space-between; font-size: 12px; color: #333; }}
.kart h3 {{ font-size: 26px; margin: 0 0 6px; }}
.kart p {{ font-size: 15px; line-height: 1.45; color: #2c2c2c; margin: 0; max-width: 420px; }}
.rakamlar {{ display: grid; grid-template-columns: 1.25fr 1fr 1fr; grid-template-rows: 190px 190px; gap: 8px; }}
.rakam {{ padding: 14px 16px; border-radius: 2px; display: flex; flex-direction: column; justify-content: space-between; }}
.rakam b {{ font-size: 50px; font-weight: 400; color: {KOYU}; line-height: 1; }}
.rakam span {{ font-size: 12px; color: #333; line-height: 1.4; max-width: 200px; }}
.rakam.buyuk {{ grid-row: span 2; background: {KOYU}; }}
.rakam.buyuk b {{ color: #fff; font-size: 72px; }}
.rakam.buyuk span {{ color: #ddd; font-size: 14px; max-width: 280px; }}
.alt-not {{ margin-top: 48px; padding-top: 14px; border-top: 1px solid #d9d6d0; font-size: 12px; color: #777; }}
.sayfa-baslik {{ font-size: 40px; margin: 28px 0 8px; }}
[data-testid="stMetric"] {{ background: #fff; padding: 12px 14px; border-radius: 2px; }}
.stApp {{ font-size: 16px; }}
.intro {{ display: grid; grid-template-columns: 1fr 1fr; gap: 36px; align-items: center; margin: 76px 0 28px; }}
.intro img {{ width: 100%; height: 340px; object-fit: cover; border-radius: 2px; display: block; }}
.intro h2 {{ font-size: 40px; line-height: 1.1; margin: 0 0 16px; }}
.intro p {{ font-size: 16px; line-height: 1.65; color: #444; margin: 0; max-width: 480px; }}
.rakam.buyuk {{ background-size: cover; background-position: center; }}
.banner {{ position: relative; height: 230px; border-radius: 2px; overflow: hidden; margin: 10px 0 28px; }}
.banner .foto {{ position: absolute; inset: 0; background-size: cover; background-position: center; z-index: 0; }}
.banner::before {{ content: ""; position: absolute; inset: 0; z-index: 1;
  background: linear-gradient(90deg, rgba(242,241,239,.96) 0%, rgba(242,241,239,.75) 40%, rgba(242,241,239,0) 72%); }}
.banner h2 {{ position: absolute; z-index: 2; left: 30px; top: 52px; margin: 0; font-size: 44px; }}
.banner p {{ position: absolute; z-index: 2; left: 32px; top: 120px; margin: 0; max-width: 470px; font-size: 16px; line-height: 1.5; color: #333; }}
.sonuc-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 6px 0 30px; }}
.sonuc {{ background: #fff; padding: 16px; min-height: 160px; border-radius: 2px; display: flex; flex-direction: column; justify-content: space-between; }}
.sonuc b {{ font-size: 32px; font-weight: 400; color: {KOYU}; line-height: 1.05; }}
.sonuc .etiket {{ font-size: 14px; color: #444; line-height: 1.4; }}
.sonuc .durum {{ font-size: 12px; font-weight: 600; letter-spacing: .03em; text-transform: uppercase; }}
.durum.evet {{ color: #3f6b50; }} .durum.sinirda {{ color: #8a6a2c; }} .durum.hayir {{ color: #8a3b3b; }}
.kisa-not {{ font-size: 14px; color: #555; margin: -12px 0 18px; }}
@keyframes yukariBelir {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes belir {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes yakinlas {{ from {{ transform: scale(1.08); }} to {{ transform: scale(1); }} }}
[data-testid="stMain"] [data-testid="stElementContainer"] {{ animation: yukariBelir .5s cubic-bezier(.2,.7,.2,1) both; }}
.sayfa-baslik {{ animation: yukariBelir .6s cubic-bezier(.2,.7,.2,1) both; }}
.hero {{ animation: belir .7s ease both; }}
.hero-foto {{ animation: yakinlas 2.4s cubic-bezier(.2,.7,.2,1) both; }}
.hero h1 {{ animation: yukariBelir .9s .25s cubic-bezier(.2,.7,.2,1) both; }}
.hero-kart {{ animation: yukariBelir .9s .45s cubic-bezier(.2,.7,.2,1) both; }}
.st-key-giris_butonlar {{ animation: yukariBelir .9s .6s cubic-bezier(.2,.7,.2,1) both; }}
.bolum, .kart, .rakam, .intro {{ animation: yukariBelir .8s cubic-bezier(.2,.7,.2,1) both; }}
.banner {{ animation: belir .6s ease both; }} .banner .foto {{ animation: yakinlas 2.4s cubic-bezier(.2,.7,.2,1) both; }}
.banner h2, .banner p {{ animation: yukariBelir .8s .15s cubic-bezier(.2,.7,.2,1) both; }}
.sonuc {{ animation: yukariBelir .7s cubic-bezier(.2,.7,.2,1) both; }}
.sonuc:nth-child(2) {{ animation-delay: .08s; }} .sonuc:nth-child(3) {{ animation-delay: .16s; }} .sonuc:nth-child(4) {{ animation-delay: .24s; }}
.rakam:nth-child(2) {{ animation-delay: .08s; }} .rakam:nth-child(3) {{ animation-delay: .16s; }}
.rakam:nth-child(4) {{ animation-delay: .24s; }} .rakam:nth-child(5) {{ animation-delay: .32s; }}
.kart:nth-child(2) {{ animation-delay: .1s; }}
@supports (animation-timeline: view()) {{
  .bolum, .kart, .rakam, .intro {{ animation-timeline: view(); animation-range: entry 0% cover 28%; animation-duration: auto; animation-delay: 0s; }}
}}
.kart, .rakam {{ transition: translate .35s cubic-bezier(.2,.7,.2,1), box-shadow .35s; }}
.kart:hover, .rakam:hover {{ translate: 0 -4px; box-shadow: 0 10px 24px rgba(0,0,0,.08); }}
.st-key-cta_sim button, .st-key-cta_tahmin button {{ transition: opacity .25s, translate .25s; }}
.st-key-cta_sim button:hover, .st-key-cta_tahmin button:hover {{ translate: 0 -2px; }}
.st-key-sayfa button {{ transition: background .3s ease, color .3s ease; }}
.st-key-sayfa button:hover {{ background: #ecebe8; }}
[data-testid="stMetric"] {{ transition: box-shadow .3s; }}
[data-testid="stMetric"]:hover {{ box-shadow: 0 6px 18px rgba(0,0,0,.06); }}
@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation: none !important; transition: none !important; }} }}
</style>""", unsafe_allow_html=True)

YAS_GRUPLARI = [("0 to 17", 0, 17, 9.0), ("18 to 29", 18, 29, 23.5), ("30 to 49", 30, 49, 39.5),
                ("50 to 69", 50, 69, 59.5), ("70 or Older", 70, 200, 80.0)]
YATIS = {"Acil (Emergency)": "Emergency", "Travma (Trauma)": "Trauma", "Acele (Urgent)": "Urgent", "Planlı (Elective)": "Elective"}
ONCELIK = {"Emergency": 3, "Trauma": 3, "Urgent": 2, "Elective": 1}
ONCELIK_ADI = {3: "Yüksek (acil/travma)", 2: "Orta (acele)", 1: "Düşük (planlı)"}
KATEGORI = {"BLD": "Kan hastalıkları", "CIR": "Dolaşım sistemi", "DIG": "Sindirim sistemi", "EAR": "Kulak",
            "END": "Endokrin ve metabolizma", "EYE": "Göz", "FAC": "Sağlık hizmetini etkileyen faktörler",
            "GEN": "Böbrek ve üreme sistemi", "INF": "Enfeksiyon hastalıkları", "INJ": "Yaralanma ve zehirlenme",
            "MAL": "Doğumsal anomaliler", "MBD": "Ruh sağlığı ve bağımlılık", "MUS": "Kas-iskelet sistemi",
            "NEO": "Tümörler", "NVS": "Sinir sistemi", "PNL": "Doğum öncesi ve yenidoğan dönemi",
            "PRG": "Gebelik ve doğum", "RSP": "Solunum sistemi", "SKN": "Deri", "SYM": "Belirti ve bulgular"}
YONTEM = {"FCFS (referans)": "fcfs",
          "CP-SAT + gradyan artırma (ana yöntem)": "cpsat_gb",
          "CP-SAT + %90 üst sınır": "cpsat_q90",
          "CP-SAT + tanı riski sınırı (ek senaryo)": "cpsat_gb_kad"}


# veri ve model
@st.cache_resource
def model_yukle():
    return joblib.load("tahmin_modelleri.joblib")


@st.cache_data
def kodlama_tablolari(m=100):
    d = pd.read_parquet("analiz_verisi.parquet",
                        columns=["los", "kume", "CCSR Diagnosis Code", "tani_kategori", "yas", "Type of Admission"])
    e = d[d.kume == "egitim"].copy()
    yas_ad = {orta: ad for ad, _, _, orta in YAS_GRUPLARI}
    e["yas_grubu"] = e["yas"].map(yas_ad)
    genel = float(e.los.median())

    def yumusat(g, ust):
        return (g["size"] * g["median"] + m * ust) / (g["size"] + m)

    kat = e.groupby("tani_kategori").los.agg(["median", "size"])
    kat_etki = yumusat(kat, genel).to_dict()
    tani = e.groupby("CCSR Diagnosis Code").los.agg(["median", "size"])
    tani_ust = pd.Series({k: kat_etki.get(k[:3], genel) for k in tani.index})
    tani_etki = yumusat(tani, tani_ust).to_dict()
    ty = e.groupby(["CCSR Diagnosis Code", "yas_grubu"]).los.agg(["median", "size"])
    ty_ust = pd.Series([tani_etki[k[0]] for k in ty.index], index=ty.index)
    tt = e.groupby(["CCSR Diagnosis Code", "Type of Admission"]).los.agg(["median", "size"])
    tt_ust = pd.Series([tani_etki[k[0]] for k in tt.index], index=tt.index)
    return {"genel": genel, "kat": kat_etki, "tani": tani_etki,
            "tani_yas": yumusat(ty, ty_ust).to_dict(), "tani_tur": yumusat(tt, tt_ust).to_dict(),
            "tani_n": tani["size"].to_dict(), "tani_medyan": tani["median"].to_dict()}


@st.cache_data
def tani_listesi():
    s = pd.read_csv("tani_sozlugu.csv", encoding="utf-8-sig", dtype={"CCSR Diagnosis Code": str})
    s["kategori"] = s["CCSR Diagnosis Code"].str[:3]
    s["kayit"] = pd.to_numeric(s["kayit"], errors="coerce").fillna(0)
    return s[s.kategori.isin(KATEGORI)].sort_values("kayit", ascending=False)


@st.cache_data
def risk_tablosu():
    t = pd.read_csv("tani_riski_tablosu_v2.csv", encoding="utf-8-sig")
    try:
        v = pd.read_csv("tani_riski_vefat_karsilastirma.csv", encoding="utf-8-sig")[["kod", "vefat"]]
        t = t.merge(v, on="kod", how="left")
    except FileNotFoundError:
        t["vefat"] = np.nan
    t["sinir"] = t.kod.map(sd.ref_sinir)
    return t.set_index("kod")


@st.cache_data
def havuz_yukle():
    return pd.read_parquet("test_tahminleri.parquet")


@st.cache_data(show_spinner=False)
def simulasyon(yogunluk, tohum, yontem, olcum, yatak=15):
    sd.SERVIS_SAYISI, sd.YATAK_PER_SERVIS = 2, int(yatak)
    sd.OLCUM = float(olcum)
    akis = sd.hasta_akisi(havuz_yukle(), yogunluk, tohum)
    t0 = time.time()
    sonuc, olay = sd.simule_et(akis, yontem, tohum, detay=True)
    sonuc["sure_sn"] = time.time() - t0
    return sonuc, olay


def sinir_yazi(g):
    return "sınır yok" if not np.isfinite(g) else f"{g:.0f} gün"


def fark_ga(v, ref):
    d = v - ref; m = ref.mean()
    h = stats.t.ppf(.975, len(d) - 1) * d.std() / np.sqrt(len(d))
    return 100 * d.mean() / m, 100 * (d.mean() - h) / m, 100 * (d.mean() + h) / m


# arayüz
SAYFALAR = ["Ana sayfa", "Tahmin", "Simülasyon", "Sonuçlar", "Tanı riski"]
YONTEM_SIM = {"CP-SAT (ana yöntem)": "cpsat_gb", "CP-SAT + %90 üst sınır": "cpsat_q90",
              "CP-SAT + bekleme sınırı 14 gün": "cpsat_gb_w14", "CP-SAT + tanı riski sınırı": "cpsat_gb_kad"}
YOGUNLUK_AD = {0.65: "Düşük", 0.80: "Orta", 0.95: "Yüksek"}
if "sayfa" not in st.session_state or st.session_state.sayfa not in SAYFALAR + [None]:
    st.session_state.sayfa = "Ana sayfa"


def menu_degisti():
    if st.session_state.sayfa is None:
        st.session_state.sayfa = st.session_state.get("son_sayfa", "Ana sayfa")
    st.session_state.son_sayfa = st.session_state.sayfa


def git(hedef):
    st.session_state.sayfa = st.session_state.son_sayfa = hedef


def resim(ad):
    yol = f"demo/assets/{ad}"
    return f"data:image/jpeg;base64,{gorsel_b64(yol)}" if os.path.exists(yol) else ""


def banner(foto, baslik, alt):
    st.markdown(f'<div class="banner"><div class="foto" style="background-image:url({resim(foto)})"></div>'
                f'<h2>{baslik}</h2><p>{alt}</p></div>', unsafe_allow_html=True)


ust1, ust2 = st.columns([1, 3], vertical_alignment="center")
ust1.markdown('<div class="marka">YATAK·KDS<span>karar destek prototipi</span></div>', unsafe_allow_html=True)
with ust2:
    st.segmented_control("Menü", SAYFALAR, key="sayfa", on_change=menu_degisti, label_visibility="collapsed")
sayfa = st.session_state.sayfa or "Ana sayfa"

# ana sayfa
if sayfa == "Ana sayfa":
    foto = resim("giris.jpg")
    st.markdown(f"""
<div class="hero">
  <div class="hero-foto" style="background-image:url({foto})"></div>
  <h1>Doğru yatak,<br>doğru zamanda</h1>
  <div class="hero-kart"><p>Hastanın ne kadar yatacağını tahmin eder ve yatakları öncelik kurallarını bozmadan planlar.</p></div>
</div>""", unsafe_allow_html=True)
    with st.container(key="giris_butonlar"):
        b1, b2 = st.columns(2)
        b1.button("Simülasyonu dene", key="cta_sim", on_click=git, args=("Simülasyon",))
        b2.button("Yatış süresini tahmin et", key="cta_tahmin", on_click=git, args=("Tahmin",))

    st.markdown(f"""
<div class="intro">
  <div><h2>Bekleme çoğu zaman<br>planlamadan doğar</h2>
  <p>Yataklar genelde geliş sırasına göre verilir. Bu sistem her hastanın ne kadar kalacağını tahmin eder
  ve yatakları buna göre planlar. Acil hasta her zaman önce yerleşir.</p></div>
  <img src="{resim('bakim.jpg')}" alt="Yatak planı çizimi">
</div>
<div class="ikili">
  <div class="kart" style="background:#CBD3D8"><div class="ust"><span>[A]</span><span>Daha kısa bekleme</span></div>
    <div><h3>Hastalar için</h3><p>Yatak beklemesi azalır. Ertelenemeyecek tanılar bekleme sınırıyla korunur.</p></div></div>
  <div class="kart" style="background:#BCAB8F"><div class="ust"><span>[B]</span><span>Daha iyi planlama</span></div>
    <div><h3>Hastane için</h3><p>Her hasta için tahmini yatış süresi ve servis için hazır bir yatak planı.</p></div></div>
</div>
<div class="bolum"><h2>Rakamlarla</h2></div>
<div class="rakamlar">
  <div class="rakam buyuk" style="background-image: linear-gradient(180deg, rgba(20,20,20,.62), rgba(20,20,20,.48) 45%, rgba(20,20,20,.78)), url({resim('servis.jpg')})">
    <b>1,93 M</b><span>yatış kaydı kullanıldı (SPARCS 2023)</span></div>
  <div class="rakam" style="background:#CBD3D8"><b>%12</b><span>daha doğru yatış süresi tahmini</span></div>
  <div class="rakam" style="background:#fff"><b>%11</b><span>daha az yatak beklemesi (orta yoğunluk)</span></div>
  <div class="rakam" style="background:#fff"><b>0</b><span>öncelik ihlali</span></div>
  <div class="rakam" style="background:#CBD3D8"><b>%16</b><span>riskli hastalarda daha az bekleme</span></div>
</div>
<div class="alt-not">Araştırma prototipidir; klinik karar için kullanılmaz · TÜBİTAK 2209-A · Biruni Üniversitesi Bilgisayar Mühendisliği</div>
""", unsafe_allow_html=True)

# tahmin
if sayfa == "Tahmin":
    st.markdown('<h2 class="sayfa-baslik">Yatış süresi tahmini</h2>', unsafe_allow_html=True)
    st.markdown('<div class="kisa-not">Hastanın bilgilerini girin; sistem kaç gün yatacağını tahmin etsin.</div>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    yas = s1.number_input("Yaş", 0, 110, 72)
    cinsiyet = s2.radio("Cinsiyet", ["Kadın", "Erkek"], horizontal=True)
    yatis_ad = s3.selectbox("Yatış türü", list(YATIS))
    acil_servis = s1.radio("Acil servisten mi geldi?", ["Evet", "Hayır"], horizontal=True)

    tl = tani_listesi()
    kat_secenek = [k for k in KATEGORI if k in set(tl.kategori)]
    kat = s2.selectbox("Tanı kategorisi", kat_secenek, index=kat_secenek.index("CIR"), format_func=lambda k: KATEGORI[k])
    tl_k = tl[tl.kategori == kat]
    tani = s3.selectbox("Tanı", tl_k["CCSR Diagnosis Code"].tolist(),
                        format_func=lambda k: tl_k.set_index("CCSR Diagnosis Code").loc[k, "aciklama"])

    yas_grubu, yas_orta = next((ad, orta) for ad, a, b, orta in YAS_GRUPLARI if a <= yas <= b)
    tur = YATIS[yatis_ad]
    kt = kodlama_tablolari()
    kat_e = kt["kat"].get(kat, kt["genel"])
    tani_e = kt["tani"].get(tani, kat_e)
    satir = pd.DataFrame([{
        "Gender": "F" if cinsiyet == "Kadın" else "M", "Type of Admission": tur, "tani_kategori": kat,
        "yas": yas_orta, "acil_servis": 1 if acil_servis == "Evet" else 0,
        "kat_etki": kat_e, "tani_etki": tani_e,
        "tani_yas_etki": kt["tani_yas"].get((tani, yas_grubu), tani_e),
        "tani_tur_etki": kt["tani_tur"].get((tani, tur), tani_e)}])
    paket = model_yukle()
    X = paket["on_isleme"].transform(satir[paket["girdi"]["kategorik"] + paket["girdi"]["sayisal"]])
    tahmin = float(paket["gradyan_artirma"].predict(X)[0])
    ust = float(paket["kantil_ust"].predict(X)[0])

    st.write("")
    m1, m2, m3 = st.columns(3)
    m1.metric("Tahmini yatış süresi", f"{tahmin:.1f} gün")
    m2.metric("En fazla (%90 ihtimalle)", f"{ust:.1f} gün")
    m3.metric("Öncelik", {3: "Yüksek", 2: "Orta", 1: "Düşük"}[ONCELIK[tur]], help=ONCELIK_ADI[ONCELIK[tur]])

    rt = risk_tablosu()
    if tani in rt.index:
        r = rt.loc[tani]
        yuksek = bool(np.isfinite(r.sinir))
        r1, r2, r3 = st.columns(3)
        r1.metric("Beklerse ölüm riski", f"{int(r.olum)} / 10")
        r2.metric("Beklerse kalıcı hasar riski", f"{int(r.hasar)} / 10")
        r3.metric("Bekleme sınırı", sinir_yazi(r.sinir) if yuksek else "yok", help="Yüksek riskli tanılar: ölüm 9–10 → 2 gün, diğerleri → 7 gün")
        st.caption(f"Risk puanları LLM'den: {r.gerekce}.")
    with st.expander("Ayrıntı: modele giden değerler"):
        st.dataframe(satir.T.rename(columns={0: "değer"}), use_container_width=True)
        st.caption(f"Yaş {yas} → {yas_grubu} → {yas_orta}. Tanı etkileri eğitim verisinden hesaplanır.")

# simülasyon
if sayfa == "Simülasyon":
    banner("servis.jpg", "Yatak atama simülasyonu",
           "İki servisli bir hastane. Aynı hastalar önce geliş sırasıyla (FCFS), sonra seçtiğiniz yöntemle yerleştirilir.")
    c1, c4, c2, c3 = st.columns([1, 1, 1.2, 1])
    yogunluk = c1.select_slider("Hastane yoğunluğu", list(YOGUNLUK_AD), value=0.80, format_func=lambda v: YOGUNLUK_AD[v])
    yontem_ad = c2.selectbox("Yöntem", list(YONTEM_SIM))
    yatak = c4.select_slider("Servis başına yatak", [10, 15, 20, 30], value=15, help="Kapasite koşulu; raporun ana deneyi 15 yataktır")
    tohum = int(c3.number_input("Senaryo numarası", 1, 99999, 80001, help="Aynı numara aynı hasta akışını üretir. Son deneyin tekrarları: düşük 65000–65029, orta 80000–80029, yüksek 95000–95029"))
    olcum = 180
    if yogunluk == 0.95:
        st.info("Yüksek yoğunlukta simülasyon 1–3 dakika sürebilir.")

    if st.button("Simülasyonu çalıştır", type="primary"):
        st.session_state["calistir"] = (yogunluk, tohum, YONTEM_SIM[yontem_ad], olcum, yontem_ad, yatak)

    if "calistir" in st.session_state:
        yogunluk, tohum, yontem, olcum, yontem_ad, yatak = (list(st.session_state["calistir"]) + [15])[:6]
        with st.spinner("Simülasyon çalışıyor..."):
            ref, olay_ref = simulasyon(yogunluk, tohum, "fcfs", olcum, yatak)
            son, olay = simulasyon(yogunluk, tohum, yontem, olcum, yatak)

        st.subheader(f"{yontem_ad} · {YOGUNLUK_AD.get(yogunluk, yogunluk).lower()} yoğunluk · 2 × {yatak} yatak")
        d = lambda a, b: f"{100 * (a - b) / b:+.1f}% FCFS'ye göre" if b else None
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Ortalama bekleme", f"{son['ort_bekleme'] * 24:.1f} saat", d(son["ort_bekleme"], ref["ort_bekleme"]), delta_color="inverse")
        k2.metric("En uzun bekleme", f"{son['maks_bekleme']:.1f} gün", d(son["maks_bekleme"], ref["maks_bekleme"]), delta_color="inverse")
        k3.metric("Riskli hastaların beklemesi", f"{son['bekleme_yr'] * 24:.1f} saat", d(son["bekleme_yr"], ref["bekleme_yr"]), delta_color="inverse")
        k4.metric("Öncelik ihlali", f"{son['oncelik_ihlali']}")
        st.caption("Tek bir senaryonun sonucudur; rapordaki değerler 30 senaryonun ortalamasıdır. Çözücü deterministiktir: aynı senaryo her seferinde aynı sonucu verir.")

        pencere_bas, pencere_son = sd.ISINMA, sd.ISINMA + olcum
        gunler = np.arange(pencere_bas, pencere_son, 0.25)
        def kuyruk(o):
            g, y = o.gelis.to_numpy(), o.yerlesme.fillna(np.inf).to_numpy()
            return [int(((g <= t) & (y > t)).sum()) for t in gunler]
        ku = pd.DataFrame({"gün": np.tile(gunler, 2), "bekleyen": kuyruk(olay_ref) + kuyruk(olay),
                           "yöntem": ["FCFS"] * len(gunler) + [yontem_ad] * len(gunler)})
        st.markdown("**Yatak bekleyen hasta sayısı**")
        st.altair_chart(alt.Chart(ku).mark_line(strokeWidth=1.2).encode(
            x=alt.X("gün:Q", title="Gün"), y=alt.Y("bekleyen:Q", title="Bekleyen hasta"),
            color=alt.Color("yöntem:N", scale=alt.Scale(range=["#B9B3A8", "#232323"]), title=None,
                            legend=alt.Legend(orient="top"))).properties(height=240),
            use_container_width=True)

        with st.expander("Yatak planını göster"):
            a1, a2 = st.columns([1, 3])
            servis = a1.radio("Servis", [1, 2], horizontal=True)
            bas = a2.slider("Gün aralığı", int(pencere_bas), int(pencere_son) - 10, (int(pencere_bas), int(pencere_bas) + 30))
            g = olay[(olay.servis == servis) & olay.yerlesme.notna()].copy()
            g["taburcu"] = g.taburcu.fillna(pencere_son + 60)
            g = g[(g.taburcu >= bas[0]) & (g.yerlesme <= bas[1])].copy()
            g["başlangıç"], g["bitiş"] = g.yerlesme.clip(lower=bas[0]), g.taburcu.clip(upper=bas[1])
            g["öncelik"] = g.oncelik.map(ONCELIK_ADI)
            g["yüksek risk"] = np.where(np.isfinite(g.ref.astype(float)), "evet", "hayır")
            g["bekleme (saat)"] = ((g.yerlesme - g.gelis) * 24).round(1)
            g["gerçek süre"], g["tahmin"] = g.gercek, g.tahmin.round(1)
            st.altair_chart(alt.Chart(g).mark_bar(height=11, cornerRadius=2).encode(
                x=alt.X("başlangıç:Q", title="Gün", scale=alt.Scale(domain=list(bas))), x2="bitiş:Q",
                y=alt.Y("yatak:N", title=None, sort="ascending"),
                color=alt.Color("öncelik:N", scale=alt.Scale(domain=list(ONCELIK_ADI.values()), range=["#232323", "#BCAB8F", "#CBD3D8"]),
                                legend=alt.Legend(orient="top")),
                tooltip=["yatak", "öncelik", "tani", "yüksek risk", "gerçek süre", "tahmin", "bekleme (saat)"]).properties(height=380),
                use_container_width=True)

        with st.expander("Gruplara göre ortalama bekleme"):
            def grup(o, ad, anahtar):
                o = o[(o.gelis >= pencere_bas) & (o.gelis < pencere_son) & o.yerlesme.notna()]
                return ((o.yerlesme - o.gelis) * 24).groupby(anahtar(o)).mean().rename(ad)
            g1, g2 = st.columns(2)
            ak = lambda o: o.oncelik.map(ONCELIK_ADI)
            g1.markdown("**Öncelik grubuna göre (saat)**")
            g1.dataframe(pd.concat([grup(olay_ref, "FCFS", ak), grup(olay, yontem_ad, ak)], axis=1).round(1), use_container_width=True)
            rk = lambda o: pd.Series(np.where(np.isfinite(o.ref.astype(float)), "Yüksek riskli", "Diğer"), index=o.index)
            g2.markdown("**Tanı riskine göre (saat)**")
            g2.dataframe(pd.concat([grup(olay_ref, "FCFS", rk), grup(olay, yontem_ad, rk)], axis=1).round(1), use_container_width=True)

# sonuçlar
if sayfa == "Sonuçlar":
    st.markdown('<h2 class="sayfa-baslik">Deney sonuçları</h2>', unsafe_allow_html=True)
    st.markdown('<div class="kisa-not">Son deney: 3 yoğunluk × 30 senaryo × 10 yöntem = 900 simülasyon · CP-SAT, geliş sırasına göre yerleştirmeyle (FCFS) karşılaştırıldı.</div>',
                unsafe_allow_html=True)
    try:
        r = pd.read_csv("final_sonuclar.csv")
        tm = pd.read_csv("test_sonuclari.csv").rename(columns={"Unnamed: 0": "model"}).set_index("model")
        h1 = -tm.loc["gradyan_artirma", "MAE değişimi %"]
        satirlar, ozetler = [], {}
        for y in sorted(r.yogunluk.unique()):
            a = r[r.yogunluk == y]; f = a[a.politika == "fcfs"].set_index("tekrar")
            v = a[a.politika == "cpsat_gb"].set_index("tekrar")
            o, ol, ou = fark_ga(v.ort_bekleme, f.ort_bekleme)
            w, wl, wu = fark_ga(v.agirlikli_bekleme, f.agirlikli_bekleme)
            q, ql, qu = fark_ga(a[a.politika == "cpsat_q90"].set_index("tekrar").ort_bekleme, v.ort_bekleme)
            ozetler[round(y, 2)] = (o, w, wu, ql, qu)
            satirlar.append({"yoğunluk": YOGUNLUK_AD.get(round(y, 2), y),
                             "ortalama bekleme": f"{o:+.1f}% [{ol:+.1f}; {ou:+.1f}]",
                             "ağırlıklı bekleme (H2)": f"{w:+.1f}% [{wl:+.1f}; {wu:+.1f}]",
                             "%90 kantil farkı (H3)": f"{q:+.1f}% [{ql:+.1f}; {qu:+.1f}]",
                             "öncelik ihlali": int(a.oncelik_ihlali.sum())})
        o80, w80 = ozetler[0.8][0], ozetler[0.8][1]
        w95 = ozetler[0.95][1]
        yuzde = lambda x: f"{'−' if x < 0 else '+'}%{abs(x):.1f}".replace(".", ",")
        h3_fark_yok = all(ql < 0 < qu for (_, _, _, ql, qu) in ozetler.values())
        st.markdown(f"""
<div class="sonuc-grid">
  <div class="sonuc"><span class="durum evet">H1 · sağlandı</span><b>{yuzde(-h1)}</b><span class="etiket">tahmin hatası (medyan tahmine göre)</span></div>
  <div class="sonuc"><span class="durum {'evet' if o80 <= -10 else 'hayir'}">%10 hedefi · {'ulaşıldı' if o80 <= -10 else 'ulaşılamadı'}</span><b>{yuzde(o80)}</b><span class="etiket">ortalama bekleme, orta yoğunluk</span></div>
  <div class="sonuc"><span class="durum evet">H2 · orta ve yüksekte</span><b>{yuzde(w80)} / {yuzde(w95)}</b><span class="etiket">öncelik ağırlıklı bekleme</span></div>
  <div class="sonuc"><span class="durum {'hayir' if h3_fark_yok else 'evet'}">H3 · {'desteklenmedi' if h3_fark_yok else 'desteklendi'}</span><b>{'fark yok' if h3_fark_yok else 'fark var'}</b><span class="etiket">%90 kantil ile nokta tahmini</span></div>
</div>""", unsafe_allow_html=True)

        ad = {"cpsat_medyan": "Tahminsiz", "cpsat_lr": "Doğrusal regresyon", "cpsat_rf": "Random Forest",
              "cpsat_gb": "Gradyan artırma", "cpsat_q90": "%90 üst sınır", "cpsat_gercek": "Gerçek süre (üst sınır)",
              "cpsat_gb_w14": "Bekleme sınırı 14 gün", "cpsat_gb_w7": "Bekleme sınırı 7 gün"}
        rr = r[r.politika.isin(["fcfs"] + list(ad))]
        refs = rr[rr.politika == "fcfs"].set_index(["yogunluk", "tekrar"]).ort_bekleme
        rr = rr.join(refs.rename("ref"), on=["yogunluk", "tekrar"])
        oz = rr[rr.politika != "fcfs"].groupby(["yogunluk", "politika"])[["ort_bekleme", "ref"]].mean().reset_index()
        oz["degisim"] = 100 * (oz.ort_bekleme / oz.ref - 1)
        oz["yöntem"] = oz.politika.map(ad)
        oz["yoğunluk"] = oz.yogunluk.round(2).map(YOGUNLUK_AD)
        st.markdown("**CP-SAT'a hangi tahmin verilirse bekleme ne kadar azalıyor?**")
        st.altair_chart(alt.Chart(oz).mark_bar().encode(
            y=alt.Y("yöntem:N", title=None, sort=list(ad.values()), axis=alt.Axis(labelLimit=240)),
            x=alt.X("degisim:Q", title="Ortalama bekleme değişimi (%)"),
            color=alt.condition(alt.datum.politika == "cpsat_gb", alt.value("#232323"), alt.value("#CFC8BC")),
            column=alt.Column("yoğunluk:N", title=None, sort=["Düşük", "Orta", "Yüksek"]),
            tooltip=["yöntem", alt.Tooltip("degisim:Q", format=".1f")]).properties(width=220, height=190))

        with st.expander("Ayrıntılı tablo (%95 güven aralıklarıyla)"):
            st.dataframe(pd.DataFrame(satirlar).set_index("yoğunluk"), use_container_width=True)
            st.caption("%10 hedefi öneride yalnız orta yoğunluk için tanımlıdır.")
        with st.expander("Tahmin modelleri (test kümesi)"):
            tm2 = tm[["MAE", "MedAE", "RMSE", "R2"]].rename(index={"medyan_referans": "Medyan (referans)", "dogrusal_regresyon": "Doğrusal regresyon",
                                                                   "rastgele_orman": "Random Forest", "gradyan_artirma": "Gradyan artırma"})
            st.dataframe(tm2.round(3), use_container_width=True)
    except FileNotFoundError:
        st.warning("Sonuç dosyaları bulunamadı.")

    try:
        r = pd.read_csv("final_sonuclar.csv"); r["yogunluk"] = r.yogunluk.round(2)
        bs, ts = [], []
        for y in [0.65, 0.8, 0.95]:
            a = r[r.yogunluk == y]; f = a[a.politika == "fcfs"]
            for p, adi in [("fcfs", "FCFS"), ("cpsat_gb", "CP-SAT (ana yöntem)"), ("cpsat_gb_w14", "Bekleme sınırı 14 gün"), ("cpsat_gb_w7", "Bekleme sınırı 7 gün")]:
                v = a[a.politika == p]
                bs.append({"yoğunluk": YOGUNLUK_AD[y], "yöntem": adi,
                           "ortalama bekleme %": round(100 * (v.ort_bekleme.mean() / f.ort_bekleme.mean() - 1), 1),
                           "en uzun bekleme (gün)": round(v.maks_bekleme.mean(), 1),
                           "uzun yatış beklenenlerin beklemesi (saat)": round(24 * v.bekleme_uzun.mean(), 1)})
            for p, adi in [("fcfs", "FCFS"), ("cpsat_gb", "CP-SAT (ana yöntem)"), ("cpsat_gb_kad", "CP-SAT + tanı riski sınırı")]:
                v = a[a.politika == p]
                ts.append({"yoğunluk": YOGUNLUK_AD[y], "yöntem": adi,
                           "ortalama bekleme %": round(100 * (v.ort_bekleme.mean() / f.ort_bekleme.mean() - 1), 1),
                           "riskli hastaların beklemesi %": round(100 * (v.bekleme_yr.mean() / f.bekleme_yr.mean() - 1), 1),
                           "en uzun bekleyen riskli hasta (gün)": round(v.maks_yr.mean(), 1)})
        with st.expander("Bekleme sınırları (uzun yatış beklenen hastalar)"):
            st.dataframe(pd.DataFrame(bs).set_index(["yoğunluk", "yöntem"]), use_container_width=True)
            st.caption("Sınırı aşan hasta kendi öncelik sınıfında öne alınır. Uzun yatış beklenen: tahmini yatış süresi 7 gün ve üstü.")
        with st.expander("Ek senaryo: tanı riski ve bekleme sınırı"):
            st.dataframe(pd.DataFrame(ts).set_index(["yoğunluk", "yöntem"]), use_container_width=True)
            st.caption("Riskli tanılar kendi öncelik sınıfında bekleme sınırını aşınca öne alınır.")
    except FileNotFoundError:
        pass

# tanı riski
if sayfa == "Tanı riski":
    banner("bakim.jpg", "Tanı riski",
           "Her tanı için iki puan (1–10): hasta beklerse ölüm riski ve kalıcı hasar riski.")
    rt = risk_tablosu().reset_index()
    a1, a2 = st.columns([2, 1], vertical_alignment="bottom")
    ara = a1.text_input("Tanı ara", "", placeholder="ör. sepsis, stroke, CIR020")
    sadece = a2.checkbox("Yalnız yüksek riskliler", False)
    g = rt.copy()
    if ara:
        g = g[g.kod.str.contains(ara, case=False, regex=False) | g.aciklama.str.contains(ara, case=False, regex=False)]
    if sadece:
        g = g[np.isfinite(g.sinir)]
    g = g.assign(**{"bekleme sınırı": g.sinir.map(lambda s: sinir_yazi(s) if np.isfinite(s) else "—")})
    st.dataframe(g.sort_values(["olum", "hasar"], ascending=False)[["aciklama", "olum", "hasar", "bekleme sınırı", "gerekce", "kod"]]
                 .rename(columns={"aciklama": "tanı", "olum": "ölüm riski", "hasar": "kalıcı hasar", "gerekce": "gerekçe"}),
                 use_container_width=True, hide_index=True, height=440)
    st.caption("Yüksek risk: ölüm ≥ 7 ya da kalıcı hasar ≥ 8. Puanlar simülasyon varsayımıdır, klinik karar değildir.")
